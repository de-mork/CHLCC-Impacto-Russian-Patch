#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""DeepSeek proofreading / literary editing pass for the CHAOS;HEAD Love Chu☆Chu! RU patch.

Sends consecutive batches (40-50 lines) of each script / UI / subtitle file to the
DeepSeek chat completions API, with the complete tools/glossary.json embedded in the
system prompt, validates every returned line (placeholders {{TAG_XX}}, <i_block> balance,
charset) and applies the result back into extracted/*.json.

Features:
  * 40-50 concurrent HTTP workers (ThreadPoolExecutor, default 48);
  * batches of consecutive lines inside one scenario/file (default 45 lines);
  * resumable checkpoint: every finished batch is appended to a JSONL checkpoint, so an
    interrupted run never pays for the same batch twice;
  * embedded glossary + strict proofreading rules (style, declension, anti-calques,
    "do not rewrite lines that are already good");
  * automatic retries with error feedback when tags/placeholders are damaged or the
    answer is not valid JSON; a batch that still fails is left unchanged (and will be
    retried on the next run);
  * token / cost accounting from the API usage block.

Typical use:
    export DEEPSEEK_API_KEY=sk-...
    python3 tools/proofread.py --dry-run            # show batches, no API calls
    python3 tools/proofread.py                      # full proofreading run (resumable)
    python3 tools/proofread.py --limit 3            # smoke test: first 3 batches only
    python3 tools/proofread.py --retry-failed       # just rerun batches that failed
"""

from __future__ import annotations

import argparse
import concurrent.futures
import hashlib
import json
import os
import re
import sys
import threading
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402

TOOLS = Path(__file__).resolve().parent
PROMPT_VERSION = "proofread-v1"

DEFAULT_MODEL = "deepseek-chat"
DEFAULT_BASE_URL = "https://api.deepseek.com"
DEFAULT_BATCH_SIZE = 45
DEFAULT_THREADS = 48
DEFAULT_TIMEOUT = 180
DEFAULT_MAX_RETRIES = 4
DEFAULT_MAX_TOKENS = 8192

# Prices per 1M tokens (USD), DeepSeek deepseek-chat. Override with CLI flags if needed.
DEFAULT_PRICE_CACHE_HIT = 0.028
DEFAULT_PRICE_CACHE_MISS = 0.28
DEFAULT_PRICE_OUTPUT = 0.42

TAG_RE = re.compile(r"\{\{[^{}]*\}\}")
IB_OPEN = "<i_block>"
IB_CLOSE = "</i_block>"

# --------------------------------------------------------------------------- glossary


def resolve_glossary_path(explicit: str | None) -> Path:
    candidates = []
    if explicit:
        candidates.append(Path(explicit).expanduser())
    candidates += [TOOLS / "glossary.json", C.ROOT / "glossary.json"]
    for p in candidates:
        if p.is_file():
            return p.resolve()
    raise SystemExit(
        "error: glossary.json not found (expected tools/glossary.json or glossary.json in project root)"
    )


def load_glossary(path: Path) -> tuple[str, str]:
    """Return (raw_json_text, sha256 hex)."""
    raw = path.read_bytes()
    try:
        json.loads(raw.decode("utf-8"))
    except Exception as e:
        raise SystemExit(f"error: {path} is not valid JSON: {e}")
    return raw.decode("utf-8"), hashlib.sha256(raw).hexdigest()


# --------------------------------------------------------------------------- prompts

RULES = """Ты — профессиональный литературный редактор и корректор русской локализации визуальной новеллы CHAOS;HEAD Love Chu☆Chu! (PS3, Impacto).
Тебе дают батч последовательных реплик одного сценария (40–50 строк подряд). Это позволяет видеть сцену целиком: кто с кем говорит, пол и характер говорящего и собеседника, как связаны фразы и падежи между соседними строками.

Твоя задача — точечная вычитка и редактура поля `ru` каждой строки. Ориентируйся на `en` (английский оригинал) и `speaker_en`/`speaker_jp`, а также на соседние строки батча. НИЧЕГО не выдумывай от себя и не меняй смысл.

=== СЛОВАРЬ (glossary.json) — ОБЯЗАТЕЛЕН К ИСПОЛНЕНИЮ ===
Ниже полностью вшит каноничный glossary.json. Все имена, прозвища, термины, фирменные фразы, стили персонажей и антикальки должны строго соответствовать ему.
{glossary}

=== ЖЁСТКИЕ ПРАВИЛА КОРРЕКТУРЫ ===

1) ГЛОССАРИЙ И ФИРМЕННЫЕ ФРАЗЫ
- Приведи все имена, прозвища, термины и фирменные фразы к единому стандарту из словаря: «Сэйра-тан», «большой дурачок☆», «Сомкни уста, дурачок☆!», «Гари-Гари-кун», «Биси!», «Ди-меч», «гигаломаньяк», «реалбут», «Триггер иллюзий», «НОЗОМИ», «Безумие Нового Поколения», «Чьи это глаза?» (с сохранением ☆, если она есть в оригинале), «Отимуся☆Компилер», «Самурай☆Конденсер», «Бусидо☆Транзистор», «Нейдхардт», «Фантазм» и т.д.
- Следи, чтобы окончания/падежи имён и терминов соответствовали пометкам «склоняется / НЕ склоняется» в glossary.json.

2) СКЛОНЕНИЕ ИМЁН, ФАМИЛИЙ И НАЗВАНИЙ (исправляй все ошибки нейроперевода)
- НЕ склоняются вообще (остаются неизменными во всех падежах): Такуми, Таку, Рими, Нанами, Кодзуэ, Кодзу-пии, Аясэ, Юа, Дайсукэ, Кацуко, Ясудзи, Мамору, Мисуми, Нисидзё, Аои, Кисимото, Кусуноки, Момосэ, Оргель, Эрин, ФЭС, НОЗОМИ, Blood Tune, @channel, Сэйра-тан, Эрин-тан, Эрин-фрэй.
  Убирай искажения вроде «Римиу», «с Нанамией», «у Такумия», «про Кодзую», «с Аясэй», «Такуми-сану» (если имя не склоняется — перестраивай фразу: «с Такуми», «у Такуми», «о Кодзуэ»).
- Склоняются по стандартным правилам русского языка: Сэна (Сэны, Сэне, Сэну, Сэной), Миа (Мии, Мие, Мию), Сэйра (Сэйры, Сэйре, Сэйру), Сакихата (Сакихаты, Сакихате, Сакихату), Орихара (Орихары, Орихаре), Сёгун (Сёгуна, Сёгуну, Сёгуном), Бан (Бана, Бану, Баном), Сува (Сувы, Суве, Суву), Такасина (Такасины, Такасине), Хадзуки/Сино и т.д. — строго по glossary.json.
- Локация Сибуя ОБЯЗАТЕЛЬНО склоняется по всем падежам: «в Сибуе», «по Сибуе», «Сибую», «из Сибуи», «к Сибуе». Полностью вычисти вариант «Шибуя» и несклоняемую форму «в Сибуя».

3) ГРАММАТИКА, ПАДЕЖИ, РОД
- Проверяй мужской/женский род глаголов и прилагательных (прошедшее время: «сказал/сказала», «готов/готова»), особенно когда персонаж говорит о себе или обращается к собеседнику, а в английском род неочевиден. Ориентируйся на speaker, glossary.json (gender) и контекст сцены.
- Выравнивай падежные окончания, предлоги и согласование слов внутри длинных монологов; следи, чтобы соседние предложения не противоречили друг другу по лицу/числу/роду.

4) ОЖИВЛЕНИЕ ЛЕКСИКИ, БОРЬБА С КАЛЬКАМИ
- Заменяй сухие дословные переводы с английского, канцелярит и топорные выражения на естественную живую русскую речь:
  - «отаку-урод» -> «мерзкий отаку» / «задрот-извращенец» / «отаку-извращенец» (калька запрещена);
  - «имеет смысл» / «иметь смысл» -> «логично» / «сходится» / «в этом есть логика»;
  - «я в порядке» -> «я в норме» / «со мной всё нормально» / «всё ок»;
  - «что за чёрт» -> «какого хрена» / «что за хрень» / «какого чёрта» (по характеру персонажа);
  - «сделай мне одолжение» -> «будь добр» / «выручи» / «избавь меня от этого»;
  - «не могу помочь, но» -> «ничего не могу с собой поделать» / «невольно»;
  - и аналогичные англицизмы/кальки (см. anti_calques в glossary.json).
- Обязательно держи стиль каждого персонажа из glossary.json:
  - Такуми: внутренние монологи — острый, слегка циничный отаку- и двачерский вайб, ирония, живой сленг, уместная грубоватость/мат в мыслях, без канцелярита; вслух с людьми (особенно с девушками) — зажатость, неуверенность, заикание («Э-э...», «Р-Разве...», «П-погоди...»).
  - Рими — дружелюбная, тёплая, живая, зовёт Такуми «Таку», фирменное «Биси!».
  - Нанами — энергичная, заботливая, ворчливая, зовёт брата «братик»/«братец» (без «онии-тян»).
  - Сэна — резкая, серьёзная, прямолинейная, грубоватая; любит Гари-Гари-кун.
  - Кодзуэ — милая детская речь от третьего лица («Кодзу-пии»), наивный тон.
  - Аясэ — возвышенно-загадочная, готичная, мистическая.
  - Юа — вежливая, мягкая, скромная («Вы», «Такуми-кун»).
  - Миа — более резкая, язвительная, недоверчивая.
  - Сэйра — игриво-снисходительная, «большой дурачок☆».
  - Эрин — высокомерная цундэрэ-лоли, «Сомкни уста, дурачок☆!», «плебей».
  - Сёгун, Бан, Сува, Мисуми, Момосэ, Хатано, Сино, Норосэ, Такасина, Вакуи — согласно style из glossary.json.

5) ПРИНЦИП ТОЧЕЧНОЙ РЕДАКТУРЫ (НЕ ЛОМАТЬ ХОРОШЕЕ)
- Если текущая русская строка уже звучит живо, грамотно, естественно и полностью соответствует глоссарию и правилам склонения — НЕ переписывай её ради самого факта правки: верни её БЕЗ ИЗМЕНЕНИЙ (точно тот же текст).
- Меняй только те строки, где реально есть неточность перевода, кривой падеж/род/согласование, несоответствие глоссарию, потерян смысл или сухой/канцелярский/калькированный перевод.

6) ЖЕЛЕЗНАЯ СОХРАННОСТЬ ТЕХНИЧЕСКИХ ТЕГОВ
- Все служебные плейсхолдеры вида {{TAG_01}}, {{TAG_02}}, ... должны остаться в строке в ТОЧНО ТОМ ЖЕ количестве и в ТОМ ЖЕ ПОРЯДКЕ, что и в исходном `ru`. Нельзя удалять, дублировать, переставлять, менять цифры или добавлять новые плейсхолдеры.
- Теги курсива <i_block>...</i_block> должны остаться в том же количестве (столько же открывающих и закрывающих), с тем же текстом внутри; не ломай и не вкладывай их друг в друга.
- Не добавляй и не удаляй символы ☆, ★, ♪, если они есть/отсутствуют в исходной строке: ☆ в фирменных фразах сохраняется, если она есть в оригинале строки.
- Не меняй поля id и не добавляй новых строк. Возвращай только JSON.

=== ФОРМАТ ОТВЕТА ===
Верни строго один JSON-объект без markdown и без пояснений:
{"items": [{"id": "<id из запроса>", "ru": "<итоговый русский текст>"}, ...]}
В `items` должны быть ВСЕ id из запроса, каждый ровно один раз, в том же порядке. Поле `ru` — итоговый текст (изменённый или исходный, если строка уже хороша)."""


def build_system_prompt(glossary_text: str) -> str:
    return RULES.replace("{glossary}", glossary_text)


# --------------------------------------------------------------------------- validation


class Validator:
    def __init__(self):
        cs = C.parse_charset_lua(C.CHARSET_RU) if C.CHARSET_RU.exists() else C.ru_charset_dict()
        self.charset = set(cs["CharsetStr"])

    @staticmethod
    def tag_seq(text: str) -> list[str]:
        return TAG_RE.findall(text)

    def validate(self, old_ru: str, new_ru: str, tags: dict, kind: str) -> list[str]:
        errors: list[str] = []
        if not isinstance(new_ru, str) or not new_ru.strip():
            return ["empty ru"]
        if TAG_RE.findall(old_ru) != TAG_RE.findall(new_ru):
            errors.append(
                "placeholders changed: old=%r new=%r"
                % (TAG_RE.findall(old_ru), TAG_RE.findall(new_ru))
            )
        if old_ru.count(IB_OPEN) != new_ru.count(IB_OPEN) or old_ru.count(IB_CLOSE) != new_ru.count(IB_CLOSE):
            errors.append(
                "i_block count changed: old=%d/%d new=%d/%d"
                % (old_ru.count(IB_OPEN), old_ru.count(IB_CLOSE), new_ru.count(IB_OPEN), new_ru.count(IB_CLOSE))
            )
        errs, _warns = C.validate_template(new_ru, tags or {}, self.charset)
        for e in errs:
            if e not in errors:
                errors.append(e)
        if kind == "ui" and ("\n" in new_ru or "\r" in new_ru):
            errors.append("newline is not allowed in Lua UI strings")
        return errors


# --------------------------------------------------------------------------- tasks / batching


@dataclass
class Batch:
    key: str
    kind: str  # scripts / ui / subs
    file: str  # json file name without dir (or script stem)
    rel_json: str  # path relative to project root
    start: int  # index within kind
    end: int
    records: list[dict]  # payload dicts {id, speaker_en, speaker_jp, en, ru}
    olds: dict[str, str] = field(default_factory=dict)
    tags: dict[str, dict] = field(default_factory=dict)


KIND_LABELS = {"scripts": "scripts", "ui": "ui_lua", "subs": "subtitles"}


def rec_payload(rec: dict, kind: str) -> dict:
    p = {
        "id": rec["id"],
        "speaker_en": rec.get("speaker_en", "") or "",
        "speaker_jp": rec.get("speaker_jp", "") or "",
        "en": rec.get("en", "") or "",
        "ru": rec.get("ru", "") or "",
    }
    if kind == "subs":
        p["style"] = rec.get("style", "") or ""
    elif kind == "ui":
        p["kind"] = rec.get("kind", "") or ""
    return p


def make_batches(kind: str, records: list[dict], rel_json: str, batch_size: int, ctx_hash_seed: str) -> list[Batch]:
    """Split records into batches of consecutive lines.

    scripts: exclude skip records, consecutive inside one *.json script.
    ui_lua: one file, consecutive order.
    subs: group consecutive records by their source .ass file, then chunk each file.
    """
    batches: list[Batch] = []
    if kind == "ui":
        chunks = [(0, [r for r in records if (r.get("ru") or "").strip()])]
    elif kind == "subs":
        chunks = []
        cur: list[dict] = []
        cur_start = 0
        for i, r in enumerate(records):
            if not (r.get("ru") or "").strip():
                continue
            if cur and r.get("file") != cur[0].get("file"):
                chunks.append((cur_start, cur))
                cur = []
            if not cur:
                cur_start = i
            cur.append(r)
        if cur:
            chunks.append((cur_start, cur))
    else:
        chunks = [(0, [r for r in records if not r.get("skip") and (r.get("ru") or "").strip()])]

    for chunk_start, recs in chunks:
        for off in range(0, len(recs), batch_size):
            part = recs[off:off + batch_size]
            payloads = [rec_payload(r, kind) for r in part]
            h = hashlib.sha256()
            h.update(PROMPT_VERSION.encode())
            h.update(ctx_hash_seed.encode())
            h.update(kind.encode())
            h.update(rel_json.encode())
            for p in payloads:
                # ru is intentionally excluded from the hash: already proofread batches keep
                # their key after we modify ru, so they are not sent again on resume.
                h.update(json.dumps(
                    {k: p[k] for k in ("id", "speaker_en", "speaker_jp", "en") if k in p},
                    ensure_ascii=False, sort_keys=True).encode())
            key = f"{kind}:{rel_json}:{chunk_start + off}:{len(part)}:{h.hexdigest()[:16]}"
            batches.append(Batch(
                key=key, kind=kind, file=Path(rel_json).stem, rel_json=rel_json,
                start=chunk_start + off, end=chunk_start + off + len(part),
                records=payloads,
                olds={r["id"]: (r.get("ru") or "") for r in part},
                tags={r["id"]: (r.get("tags") or {}) for r in part},
            ))
    return batches


def load_all_batches(args, glossary_sha: str, batch_size: int) -> list[Batch]:
    batches: list[Batch] = []
    only = set(args.only.split(",")) if args.only else {"scripts", "ui", "subs"}
    if "scripts" in only:
        for jp in sorted((C.EXTRACTED / "scripts").glob("*.json")):
            recs = C.load_json(jp)
            rel = jp.relative_to(C.ROOT).as_posix()
            batches += make_batches("scripts", recs, rel, batch_size, glossary_sha)
    if "ui" in only:
        jp = C.EXTRACTED / "ui_lua.json"
        if jp.exists():
            recs = C.load_json(jp)
            batches += make_batches("ui", recs, "extracted/ui_lua.json", batch_size, glossary_sha)
    if "subs" in only:
        jp = C.EXTRACTED / "subtitles.json"
        if jp.exists():
            recs = C.load_json(jp)
            batches += make_batches("subs", recs, "extracted/subtitles.json", batch_size, glossary_sha)
    return batches


# --------------------------------------------------------------------------- API client


def chat_completion(url: str, api_key: str, payload: dict, timeout: int) -> tuple[dict, int]:
    """POST JSON to the API; returns (response_json, http_status). Retries network errors."""
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    last_err: Exception | None = None
    for attempt in range(6):
        req = urllib.request.Request(
            url, data=data, method="POST",
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {api_key}",
                "Accept": "application/json",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                raw = resp.read().decode("utf-8")
                return json.loads(raw), resp.status
        except urllib.error.HTTPError as e:
            body = ""
            try:
                body = e.read().decode("utf-8", "replace")[:500]
            except Exception:
                pass
            if e.code in (429, 500, 502, 503, 504, 520, 522, 524):
                last_err = RuntimeError(f"HTTP {e.code}: {body}")
                time.sleep(min(2 ** attempt, 20) + (hash(e.code) % 3))
                continue
            raise RuntimeError(f"HTTP {e.code}: {body}")
        except Exception as e:  # URLError, timeout, JSON decode
            last_err = e
            time.sleep(min(2 ** attempt, 20))
    raise RuntimeError(f"API request failed after retries: {last_err}")


def parse_items(content: str, expected_ids: list[str]) -> tuple[dict[str, str] | None, str | None]:
    """Extract {"items":[{id,ru}]} from model content; returns (mapping, error)."""
    if not isinstance(content, str) or not content.strip():
        return None, "empty model answer"
    s = content.strip()
    if s.startswith("```"):
        s = re.sub(r"^```[a-zA-Z]*\s*", "", s)
        s = re.sub(r"\s*```$", "", s)
    try:
        obj = json.loads(s)
    except Exception:
        i, j = s.find("{"), s.rfind("}")
        if i == -1 or j <= i:
            return None, "no JSON object in model answer"
        try:
            obj = json.loads(s[i:j + 1])
        except Exception as e:
            return None, f"invalid JSON: {e}"
    if isinstance(obj, list):
        items = obj
    elif isinstance(obj, dict) and "items" in obj:
        items = obj["items"]
    elif isinstance(obj, dict) and all(isinstance(v, str) for v in obj.values()):
        items = [{"id": k, "ru": v} for k, v in obj.items()]
    else:
        return None, "JSON has no 'items' list"
    if not isinstance(items, list):
        return None, "'items' is not a list"
    out: dict[str, str] = {}
    for it in items:
        if not isinstance(it, dict) or "id" not in it or "ru" not in it:
            return None, "item without id/ru"
        rid = str(it["id"])
        if rid in out:
            return None, f"duplicate id {rid}"
        out[rid] = it["ru"]
    missing = [i for i in expected_ids if i not in out]
    if missing:
        return None, f"missing ids: {missing[:5]}"
    extra = [i for i in out if i not in set(expected_ids)]
    if extra:
        return None, f"unknown ids: {extra[:5]}"
    return out, None


@dataclass
class Usage:
    prompt: int = 0
    completion: int = 0
    cache_hit: int = 0
    cache_miss: int = 0

    def add(self, u: dict):
        if not isinstance(u, dict):
            return
        self.prompt += int(u.get("prompt_tokens", 0) or 0)
        self.completion += int(u.get("completion_tokens", 0) or 0)
        hit = u.get("prompt_cache_hit_tokens")
        miss = u.get("prompt_cache_miss_tokens")
        if hit is None and miss is None:
            miss = self.prompt
        self.cache_hit += int(hit or 0)
        self.cache_miss += int(miss or 0)

    def to_dict(self) -> dict:
        return {"prompt_tokens": self.prompt, "completion_tokens": self.completion,
                "prompt_cache_hit_tokens": self.cache_hit, "prompt_cache_miss_tokens": self.cache_miss}

    def cost(self, p_hit: float, p_miss: float, p_out: float) -> float:
        return (self.cache_hit * p_hit + self.cache_miss * p_miss + self.completion * p_out) / 1_000_000.0


# --------------------------------------------------------------------------- worker


def process_batch(batch: Batch, system_prompt: str, args, validator: Validator, api_key: str) -> dict:
    """Run one batch against the API with validation retries. Thread-safe."""
    url = args.base_url.rstrip("/") + "/chat/completions"
    expected_ids = [p["id"] for p in batch.records]
    usage = Usage()
    feedback = ""
    last_errors: list[str] = []
    max_attempts = max(1, args.max_retries + 1)
    for attempt in range(max_attempts):
        user_payload = json.dumps({"items": batch.records}, ensure_ascii=False, separators=(",", ":"))
        user_msg = (
            "Проверь и при необходимости отредактируй поле ru у каждой строки ниже. "
            "Верни строго JSON {\"items\":[{\"id\":...,\"ru\":...}]} со всеми id.\n\n"
            + user_payload
        )
        if feedback:
            user_msg += "\n\n=== ОШИБКА ПРЕДЫДУЩЕГО ОТВЕТА — ИСПРАВЬ И ВЕРНИ ЗАНОВО ===\n" + feedback
        payload = {
            "model": args.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_msg},
            ],
            "temperature": args.temperature if attempt == 0 else 0.0,
            "max_tokens": args.max_tokens,
            "response_format": {"type": "json_object"},
            "stream": False,
        }
        try:
            resp, _status = chat_completion(url, api_key, payload, args.timeout)
        except Exception as e:
            last_errors = [f"API error: {e}"]
            time.sleep(min(3 * (attempt + 1), 15))
            continue
        usage.add(resp.get("usage", {}))
        try:
            content = resp["choices"][0]["message"]["content"]
        except Exception:
            last_errors = ["malformed API response (no choices[0].message.content)"]
            feedback = "; ".join(last_errors)
            continue
        items, err = parse_items(content, expected_ids)
        if err:
            last_errors = [err]
            feedback = err
            continue
        updates: dict[str, str] = {}
        errors: list[str] = []
        for rid, new_ru in items.items():
            old = batch.olds[rid]
            errs = validator.validate(old, new_ru, batch.tags.get(rid, {}), batch.kind)
            if errs:
                errors.append(f"{rid}: {'; '.join(errs)}")
                continue
            if new_ru != old:
                updates[rid] = new_ru
        if errors:
            last_errors = errors
            feedback = "\n".join(errors[:25])
            continue
        return {
            "key": batch.key, "kind": batch.kind, "file": batch.rel_json,
            "start": batch.start, "end": batch.end,
            "checked": len(expected_ids), "changed": len(updates),
            "updates": updates, "usage": usage.to_dict(),
            "attempts": attempt + 1, "ok": True, "errors": [],
        }
    return {
        "key": batch.key, "kind": batch.kind, "file": batch.rel_json,
        "start": batch.start, "end": batch.end,
        "checked": len(expected_ids), "changed": 0, "updates": {},
        "usage": usage.to_dict(), "attempts": max_attempts, "ok": False,
        "errors": last_errors[:10],
    }


# --------------------------------------------------------------------------- apply / checkpoint


def atomic_write_json(path: Path, data) -> None:
    tmp = path.with_name(path.name + ".proofread.tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, path)


def apply_result(result: dict, cache: dict[str, list[dict]]) -> None:
    updates = result.get("updates") or {}
    if not updates:
        return
    rel = result["file"]
    path = C.ROOT / rel
    recs = cache.get(rel)
    if recs is None:
        recs = C.load_json(path)
        cache[rel] = recs
    changed = 0
    for r in recs:
        rid = r.get("id")
        if rid in updates and r.get("ru") != updates[rid]:
            r["ru"] = updates[rid]
            changed += 1
    if changed:
        atomic_write_json(path, recs)


def load_checkpoint(path: Path) -> tuple[dict[str, dict], list[dict]]:
    done: dict[str, dict] = {}
    order: list[dict] = []
    if not path.exists():
        return done, order
    with path.open("r", encoding="utf-8") as f:
        for ln in f:
            ln = ln.strip()
            if not ln:
                continue
            try:
                rec = json.loads(ln)
            except Exception:
                continue
            k = rec.get("key")
            if not k or k in done or not rec.get("ok"):
                continue
            done[k] = rec
            order.append(rec)
    return done, order


def append_checkpoint(path: Path, result: dict, lock: threading.Lock) -> None:
    line = json.dumps(result, ensure_ascii=False, separators=(",", ":")) + "\n"
    with lock:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as f:
            f.write(line)
            f.flush()
            os.fsync(f.fileno())


# --------------------------------------------------------------------------- main


def main() -> int:
    ap = argparse.ArgumentParser(
        description="DeepSeek proofreading pass for extracted/*.json (resumable, glossary-driven)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    ap.add_argument("--glossary", default=None, help="path to glossary.json (default: tools/glossary.json, then ./glossary.json)")
    ap.add_argument("--api-key", default=os.environ.get("DEEPSEEK_API_KEY") or os.environ.get("DEEPSEEK_KEY") or "",
                    help="DeepSeek API key (default: $DEEPSEEK_API_KEY)")
    ap.add_argument("--model", default=DEFAULT_MODEL)
    ap.add_argument("--base-url", default=DEFAULT_BASE_URL)
    ap.add_argument("--threads", type=int, default=DEFAULT_THREADS, help="concurrent API workers (40-50 recommended)")
    ap.add_argument("--batch-size", type=int, default=DEFAULT_BATCH_SIZE, help="consecutive lines per batch (40-50)")
    ap.add_argument("--temperature", type=float, default=0.2)
    ap.add_argument("--max-tokens", type=int, default=DEFAULT_MAX_TOKENS)
    ap.add_argument("--timeout", type=int, default=DEFAULT_TIMEOUT, help="HTTP timeout per request, seconds")
    ap.add_argument("--max-retries", type=int, default=DEFAULT_MAX_RETRIES,
                    help="retries per batch when JSON is malformed or tags are damaged")
    ap.add_argument("--checkpoint", default=str(TOOLS / "proofread_checkpoint.jsonl"),
                    help="JSONL checkpoint file (default: tools/proofread_checkpoint.jsonl)")
    ap.add_argument("--only", default="", help="comma-separated subset: scripts,ui,subs (default: all)")
    ap.add_argument("--limit", type=int, default=0, help="process at most N new batches (smoke test)")
    ap.add_argument("--dry-run", action="store_true", help="build batches and print statistics without API calls")
    ap.add_argument("--show-prompts", action="store_true", help="with --dry-run: dump the system prompt and first user message")
    ap.add_argument("--price-cache-hit", type=float, default=DEFAULT_PRICE_CACHE_HIT, help="USD per 1M cached input tokens")
    ap.add_argument("--price-cache-miss", type=float, default=DEFAULT_PRICE_CACHE_MISS, help="USD per 1M uncached input tokens")
    ap.add_argument("--price-output", type=float, default=DEFAULT_PRICE_OUTPUT, help="USD per 1M output tokens")
    ap.add_argument("--usd-rub", type=float, default=80.0, help="rough USD->RUB rate for the final report (0 = disable)")
    args = ap.parse_args()

    if not (40 <= args.batch_size <= 50):
        print(f"warning: batch-size {args.batch_size} outside recommended 40-50", file=sys.stderr)
    if not (1 <= args.threads <= 128):
        raise SystemExit("error: --threads must be 1..128")

    glossary_path = resolve_glossary_path(args.glossary)
    glossary_text, glossary_sha = load_glossary(glossary_path)
    system_prompt = build_system_prompt(glossary_text)

    batches = load_all_batches(args, glossary_sha, args.batch_size)
    by_kind: dict[str, int] = {}
    lines_total = 0
    for b in batches:
        by_kind[b.kind] = by_kind.get(b.kind, 0) + 1
        lines_total += len(b.records)

    print(f"glossary: {glossary_path} (sha256 {glossary_sha[:12]}...)")
    print(f"prompt:   {len(system_prompt)} chars, {PROMPT_VERSION};  model: {args.model}")
    print(f"batches:  {len(batches)} total, {lines_total} lines; per kind: {by_kind}; batch-size={args.batch_size}")

    ckpt_path = Path(args.checkpoint).expanduser()
    if not ckpt_path.is_absolute():
        ckpt_path = (C.ROOT / ckpt_path).resolve()
    done, _order = load_checkpoint(ckpt_path)
    pending = [b for b in batches if b.key not in done]
    print(f"checkpoint: {ckpt_path} — already done {len(batches) - len(pending)} batches, pending {len(pending)}")

    # cumulative stats from checkpoint
    cum_usage = Usage()
    cum_checked = cum_changed = cum_failed = 0
    for rec in done.values():
        cum_usage.add(rec.get("usage", {}))
        cum_checked += int(rec.get("checked", 0) or 0)
        cum_changed += int(rec.get("changed", 0) or 0)

    if args.dry_run:
        print("\n[dry-run] no API calls will be made.")
        if args.show_prompts and batches:
            print("\n===== SYSTEM PROMPT =====")
            print(system_prompt)
            print("\n===== FIRST BATCH USER MESSAGE (truncated) =====")
            first = pending[0] if pending else batches[0]
            print(json.dumps({"items": first.records}, ensure_ascii=False, indent=2)[:6000])
        if pending and not (args.api_key):
            print("\nnote: DEEPSEEK_API_KEY is not set (needed for a real run).")
        return 0

    if not pending:
        print("nothing to do: all batches are already in the checkpoint")
    if pending and not args.api_key:
        raise SystemExit("error: DeepSeek API key not set; export DEEPSEEK_API_KEY=... or pass --api-key")

    if args.limit and args.limit > 0:
        pending = pending[: args.limit]
        print(f"limit: processing only first {len(pending)} pending batches")

    validator = Validator()
    cache: dict[str, list[dict]] = {}
    ckpt_lock = threading.Lock()
    run_usage = Usage()
    run_checked = run_changed = run_failed = 0
    failures: list[dict] = []

    sys.stdout.flush()
    t0 = time.time()
    total = len(pending)
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.threads) as ex:
        future_map = {
            ex.submit(process_batch, b, system_prompt, args, validator, args.api_key): b
            for b in pending
        }
        done_n = 0
        for fut in concurrent.futures.as_completed(future_map):
            b = future_map[fut]
            try:
                res = fut.result()
            except Exception as e:  # worker crashed unexpectedly
                res = {
                    "key": b.key, "kind": b.kind, "file": b.rel_json, "start": b.start, "end": b.end,
                    "checked": len(b.records), "changed": 0, "updates": {}, "usage": {},
                    "attempts": 0, "ok": False, "errors": [f"worker exception: {e}"],
                }
            done_n += 1
            run_usage.add(res.get("usage", {}))
            run_checked += int(res["checked"])
            run_changed += int(res["changed"])
            if res.get("ok"):
                apply_result(res, cache)
                append_checkpoint(ckpt_path, res, ckpt_lock)
                cum_usage.add(res.get("usage", {}))
                cum_checked += int(res["checked"])
                cum_changed += int(res["changed"])
                print(f"[{done_n}/{total}] OK {res['file']} [{res['start']}:{res['end']}] "
                      f"changed {res['changed']}/{res['checked']} attempts={res['attempts']} "
                      f"({time.time() - t0:.1f}s)", flush=True)
            else:
                run_failed += 1
                failures.append(res)
                print(f"[{done_n}/{total}] FAILED {res['file']} [{res['start']}:{res['end']}] "
                      f"errors={res['errors'][:2]}", flush=True)

    cost_run = run_usage.cost(args.price_cache_hit, args.price_cache_miss, args.price_output)
    cost_cum = cum_usage.cost(args.price_cache_hit, args.price_cache_miss, args.price_output)
    print("\n================ PROOFREADING REPORT ================")
    print(f"this run: checked {run_checked} lines, changed {run_changed}, failed batches {run_failed}")
    print(f"cumulative (checkpoint): checked {cum_checked} lines, changed {cum_changed}, "
          f"failed in this run {run_failed}, completed batches {len(done) + (total - run_failed)}/{len(batches)}")
    print(f"tokens this run: input {run_usage.prompt} (cache hit {run_usage.cache_hit}, miss {run_usage.cache_miss}), "
          f"output {run_usage.completion}")
    print(f"cost this run: ${cost_run:.4f}" + (f" (~{cost_run * args.usd_rub:.2f} RUB)" if args.usd_rub else ""))
    print(f"tokens cumulative: input {cum_usage.prompt} (cache hit {cum_usage.cache_hit}, miss {cum_usage.cache_miss}), "
          f"output {cum_usage.completion}")
    print(f"cost cumulative: ${cost_cum:.4f}" + (f" (~{cost_cum * args.usd_rub:.2f} RUB)" if args.usd_rub else ""))
    if failures:
        print("\nfailed batches (left unchanged, will be retried on next run):")
        for f in failures[:30]:
            print(f"  {f['file']} [{f['start']}:{f['end']}]: {f['errors']}")
        if len(failures) > 30:
            print(f"  ... and {len(failures) - 30} more")
    print(f"checkpoint: {ckpt_path}")
    return 0 if not failures else 2


if __name__ == "__main__":
    sys.exit(main())
