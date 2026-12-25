#!/usr/bin/env python3
"""Tilda MCP без модели: прямые вызовы https://tilda.ru/api/mcp/ через curl.

Токен — строка TILDA_MCP_TOKEN=... в .env.local (в вывод не попадает).

  python3 scripts/tilda-mcp.py list                 # проверка связи: число инструментов
  python3 scripts/tilda-mcp.py schema               # схемы всех инструментов -> data/tilda/tools.json
  python3 scripts/tilda-mcp.py call <tool> '<json>' # один вызов -> data/tilda/<tool>.json
  python3 scripts/tilda-mcp.py run <ops.json>       # пачка вызовов по порядку, стоп на первой ошибке

ops.json: [{"tool": "...", "args": {...}, "save": "имя.json"?}, ...]
  tool "head_remove_rules": args projectid, prefix, expect_min — убирает из head проекта CSS-правила с селектором от prefix (и пустые @media); копии head_before/after.json
  tool "css_remove": args projectid, start, until — вырезает из CSS проекта текст от start до until (until остаётся); иначе стоп
  tool "patch": args pageid, recordid, projectid, tab, set {поле: значение}, replace [[поле, было, стало]] — читает блок и пишет только при точном совпадении
Итог — одна строка на вызов; полные ответы — в site_v2/sonnet/data/tilda/.
"""
import json, os, re, subprocess, sys, time

URL = "https://tilda.ru/api/mcp/"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "site_v2", "sonnet", "data", "tilda")


def token():
    p = os.path.join(ROOT, ".env.local")
    for line in open(p, encoding="utf-8"):
        if line.startswith("TILDA_MCP_TOKEN="):
            v = line.split("=", 1)[1].strip().strip('"').strip("'")
            if v:
                return v
    sys.exit("ОШИБКА: в .env.local нет TILDA_MCP_TOKEN=...")


def method_of(body):
    return body.get("method", "?")


class Client:
    def __init__(self):
        self.tok = token()
        self.sid = None
        self.proto = None
        self.n = 0

    def post(self, body, timeout=120):
        cfg = [f'header = "Authorization: Bearer {self.tok}"',
               'header = "Content-Type: application/json"',
               'header = "Accept: application/json, text/event-stream"']
        if self.sid:
            cfg.append(f'header = "Mcp-Session-Id: {self.sid}"')
        if self.proto:
            cfg.append(f'header = "MCP-Protocol-Version: {self.proto}"')
        cmd = ["curl", "-sS", "-K", "-", "-D", "-", "--max-time", str(timeout),
               "-X", "POST", URL, "--data-binary", json.dumps(body, ensure_ascii=False)]
        r = subprocess.run(cmd, input="\n".join(cfg), capture_output=True, text=True)
        if r.returncode != 0:
            raise RuntimeError(f"curl {r.returncode}: {r.stderr.strip()[:200]}")
        out = r.stdout.replace("\r\n", "\n")
        head, _, data = out.partition("\n\n")
        while data.startswith("HTTP/"):  # 100 Continue, прокси, редиректы — берём последний блок
            head, _, data = data.partition("\n\n")
        status = head.split("\n")[0]
        if os.environ.get("KVT_DEBUG"):
            safe = [h for h in head.split("\n") if not h.lower().startswith(("authorization", "set-cookie"))]
            print("DEBUG", method_of(body), "|", " / ".join(safe)[:400], "| body:", data[:500].replace("\n", "⏎"), file=sys.stderr)
        for h in head.split("\n")[1:]:
            if h.lower().startswith("mcp-session-id:"):
                self.sid = h.split(":", 1)[1].strip()
        if len(status.split()) > 1 and status.split()[1] == "429" and getattr(self, "_retries", 0) < 6:
            try:
                ra = json.loads(data)["error"]["data"]["retry_at"]
            except Exception:
                ra = time.time() + 30
            wait = max(2, ra - time.time() + 1)
            print(f"    лимит Tilda — жду {int(wait)} с", file=sys.stderr)
            time.sleep(wait)
            self._retries = getattr(self, "_retries", 0) + 1
            try:
                return self.post(body, timeout)
            finally:
                self._retries = 0
        if len(status.split()) < 2 or not status.split()[1].startswith("2"):
            raise RuntimeError(f"{status}: {data.strip()[:300]}")
        if not data.strip():
            return None
        if data.lstrip().startswith("{"):
            return json.loads(data)
        msg = None  # SSE: берём последний data: с ответом
        for line in data.splitlines():
            if line.startswith("data:"):
                try:
                    j = json.loads(line[5:].strip())
                except ValueError:
                    continue
                if "result" in j or "error" in j:
                    msg = j
        return msg

    def rpc(self, method, params=None, timeout=120):
        self.n += 1
        j = self.post({"jsonrpc": "2.0", "id": self.n, "method": method, "params": params or {}}, timeout)
        if j is None:
            raise RuntimeError("пустой ответ — запустите с KVT_DEBUG=1 и пришлите строку DEBUG")
        if "error" in j:
            raise RuntimeError(json.dumps(j["error"], ensure_ascii=False)[:300])
        return j["result"]

    def start(self):
        r = self.rpc("initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                                    "clientInfo": {"name": "kvt-tilda-mcp", "version": "1"}})
        self.proto = r.get("protocolVersion", "2025-06-18")
        self.post({"jsonrpc": "2.0", "method": "notifications/initialized"})
        return self

    def call(self, tool, args, timeout=120):
        res = self.rpc("tools/call", {"name": tool, "arguments": args}, timeout)
        if res.get("isError"):
            txt = " ".join(c.get("text", "") for c in res.get("content", []))
            raise RuntimeError(f"isError: {txt[:300]}")
        return res


def save(name, obj):
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, name)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, separators=(",", ":"))
    return os.path.relpath(p, ROOT)


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    c = Client().start()
    cmd = sys.argv[1]
    if cmd in ("list", "schema"):
        tools = c.rpc("tools/list").get("tools", [])
        if cmd == "list":
            print(f"OK: {len(tools)} инструментов")
        else:
            skip = ("store", "product", "course", "member", "shop", "order", "zero")
            keep = [t for t in tools if not any(k in t["name"].lower() for k in skip)]
            print("OK:", save("tools.json", keep), f"({len(keep)} из {len(tools)}; без магазина, курсов, участников, Zero)")
    elif cmd == "call":
        tool = sys.argv[2]
        args = json.loads(sys.argv[3]) if len(sys.argv) > 3 else {}
        res = c.call(tool, args)
        print("OK:", save(f"{tool}.json", res))
    elif cmd == "run":
        ops = json.load(open(sys.argv[2], encoding="utf-8"))
        log = []
        ids = {}

        def sub(v):  # "$имя" -> recordid, полученный раньше в этой пачке
            if isinstance(v, str) and v.startswith("$") and v[1:] in ids:
                return ids[v[1:]]
            if isinstance(v, list):
                return [sub(x) for x in v]
            if isinstance(v, dict):
                return {k: (str(sub(x)) if k == "aliasrecord" else sub(x)) for k, x in v.items()}
            return v

        def patch(a):
            """Прочитать вкладку, проверить поля, заменить подстроку / записать поля."""
            base = {k: a[k] for k in ("pageid", "recordid", "projectid")}
            tab = a.get("tab", "content")
            cur = json.loads(c.call("edit_record", dict(base, tab=tab))["content"][0]["text"])
            rec, known = cur["record"], cur.get("fields", {})
            fields = {}
            for f, v in a.get("set", {}).items():
                if f not in known and f not in rec:
                    raise RuntimeError(f"поля {f} нет в блоке {a['recordid']}")
                fields[f] = v
            for f, old, new in a.get("replace", []):
                val = fields.get(f, rec.get(f, ""))
                if val.count(old) != 1:
                    raise RuntimeError(f"{a['recordid']}.{f}: «{old}» найдено {val.count(old)} раз")
                fields[f] = val.replace(old, new)
            return c.call("update_record", dict(base, tab=tab, fields=fields))

        for i, op in enumerate(ops, 1):
            t0 = time.time()
            try:
                if op["tool"] == "patch":
                    res = patch(sub(op["args"]))
                elif op["tool"] == "add_like":  # новый блок с настройками образца: src_pageid/src_recordid -> $as
                    a = sub(op["args"])
                    src = json.loads(c.call("edit_record", {"pageid": a["src_pageid"], "projectid": a["projectid"],
                                                            "recordid": a["src_recordid"], "tab": "settings"})["content"][0]["text"])["record"]
                    st = {k: v for k, v in src.items() if k not in ("recordid", "pageid", "projectid", "tplid", "id")}
                    st.update(a.get("settings", {}))
                    add = {"pageid": a["pageid"], "projectid": a["projectid"], "tplid": a.get("tplid") or int(src["tplid"])}
                    if a.get("afterid"):
                        add["afterid"] = int(a["afterid"])
                    r0 = c.call("add_record", add)
                    import re as _rx
                    m = _rx.search(r"\d{6,}", " ".join(x.get("text", "") for x in r0.get("content", [])))
                    rid = int(m.group(0))
                    base = {"pageid": a["pageid"], "projectid": a["projectid"], "recordid": rid}
                    c.call("update_record", dict(base, tab="settings", fields=st))
                    srcc = json.loads(c.call("edit_record", {"pageid": a["src_pageid"], "projectid": a["projectid"],
                                                             "recordid": a["src_recordid"], "tab": "content"})["content"][0]["text"])
                    cnt = a.get("content", {})
                    cf = {k: "" for k in srcc.get("fields", {}) if k not in cnt and not srcc["record"].get(k)}
                    cf.update(cnt)  # пустые поля образца тоже пустые: без текста-заглушки Tilda
                    if cf:
                        c.call("update_record", dict(base, tab="content", fields=cf))
                    res = {"content": [{"type": "text", "text": json.dumps({"recordid": rid})}]}
                elif op["tool"] == "find_own":  # свой блок страницы, в тексте которого есть contains -> $as
                    a = sub(op["args"])
                    pg = {"pageid": a["pageid"], "projectid": a["projectid"]}
                    recs = json.loads(" ".join(x.get("text", "") for x in c.call("get_page_records", pg).get("content", [])))
                    if isinstance(recs, dict):
                        recs = recs.get("records") or recs.get("items") or list(recs.values())[0]
                    hit = []
                    if a.get("after"):  # только блок сразу после указанного
                        ids_ = [str(r["recordid"]) for r in recs]
                        j = ids_.index(str(a["after"])) + 1
                        recs = recs[j:j + 1]
                    for r in recs:
                        if r.get("aliasrecord") or (a.get("tplid") and str(r.get("tplid")) != str(a["tplid"])):
                            continue
                        try:
                            e = c.call("edit_record", dict(pg, recordid=r["recordid"], tab="content"))["content"][0]["text"]
                        except Exception:
                            continue
                        if a["contains"] in json.loads(e).get("record", {}).__str__():
                            hit.append(r["recordid"])
                    if len(hit) != 1:
                        raise RuntimeError(f"«{a['contains']}» на {a['pageid']}: блоков {len(hit)}")
                    res = {"content": [{"type": "text", "text": json.dumps({"recordid": hit[0]})}]}
                elif op["tool"] == "cards":  # карточки-ссылки по образцу первой карточки блока src; новый блок или существующий
                    a = sub(op["args"])
                    import copy as _cp
                    def rd(pg, rid, tab):
                        return json.loads(c.call("edit_record", {"pageid": pg, "projectid": a["projectid"], "recordid": rid,
                                                                 "tab": tab})["content"][0]["text"])["record"]
                    srcc = rd(a["src_pageid"], a["src_recordid"], "content")
                    def _has(v):
                        try:
                            return a["src_marker"] in json.dumps(json.loads(v), ensure_ascii=False)
                        except ValueError:
                            return a["src_marker"] in v
                    lf = [k for k, v in srcc.items() if isinstance(v, str) and v.lstrip().startswith("[") and _has(v)]
                    if not lf:
                        save("cards_src_content.json", srcc)
                    if len(lf) != 1:
                        raise RuntimeError(f"поле списка с «{a['src_marker']}»: {lf}")
                    lf = lf[0]
                    tmpl = json.loads(srcc[lf])[0]
                    items = []
                    for m in a["items"]:
                        it = _cp.deepcopy(tmpl)
                        if set(m) <= set(tmpl):  # поля карточки напрямую
                            it.update(m); it.pop("lid", None); items.append(it); continue
                        hit = set()
                        nz = lambda x: " ".join(x.replace("&nbsp;", " ").replace("\u00a0", " ").split())
                        for k, v in it.items():
                            if not isinstance(v, str):
                                continue
                            for key, val in m.items():
                                if nz(v) == nz(key) or (key.startswith("/") and nz(v).endswith(key)):
                                    it[k] = val; hit.add(key)
                        if hit != set(m):
                            save("cards_tmpl.json", tmpl)
                            raise RuntimeError(f"в образце не найдено: {set(m) - hit}")
                        items.append(it)
                    fields = {lf: json.dumps(items, ensure_ascii=False)}
                    fields.update(a.get("content", {}))
                    if a.get("recordid"):
                        rid = int(a["recordid"])
                    else:
                        st = rd(a["src_pageid"], a["src_recordid"], "settings")
                        st = {k: v for k, v in st.items() if k not in ("recordid", "pageid", "projectid", "tplid", "id")}
                        st.update(a.get("settings", {}))
                        add = {"pageid": a["pageid"], "projectid": a["projectid"], "tplid": a["tplid"]}
                        for k in ("afterid", "beforeid"):
                            if a.get(k):
                                add[k] = int(a[k])
                        r0 = c.call("add_record", add)
                        import re as _rx
                        rid = int(_rx.search(r"\d{6,}", " ".join(x.get("text", "") for x in r0.get("content", []))).group(0))
                        c.call("update_record", {"pageid": a["pageid"], "projectid": a["projectid"], "recordid": rid,
                                                 "tab": "settings", "fields": st})
                        srcf = {k: v for k, v in srcc.items() if k != lf and k not in ("recordid", "pageid", "projectid", "tplid", "id")}
                        fields = dict(srcf, **fields)
                    c.call("update_record", {"pageid": a["pageid"], "projectid": a["projectid"], "recordid": rid,
                                             "tab": "content", "fields": fields})
                    print(f"    карточек {len(items)} в блоке {rid}")
                    res = {"content": [{"type": "text", "text": json.dumps({"recordid": rid})}]}
                elif op["tool"] == "apply_style":  # найти стиль проекта по имени и поставить его styleid в поля *_typo
                    a = sub(op["args"])
                    ps = json.loads(c.call("get_project_settings", {"projectid": a["projectid"]})["content"][0]["text"])
                    hit = [g for g in ps.get("globalstyles_json", []) if g.get("name", "").strip() == a["style_name"]]
                    if len(hit) != 1:
                        raise RuntimeError(f"стиль «{a['style_name']}»: найдено {len(hit)}")
                    sid = hit[0]["id"]
                    print(f"    {a['style_name']} = {sid}")
                    for pg, rid, field in a["targets"]:
                        base = {"pageid": pg, "projectid": a["projectid"], "recordid": rid}
                        rec = json.loads(c.call("edit_record", dict(base, tab="settings"))["content"][0]["text"])
                        if field not in rec.get("fields", {}) and field not in rec["record"]:
                            raise RuntimeError(f"{rid}: нет поля {field}")
                        try:
                            cur = json.loads(rec["record"].get(field) or "{}")
                        except ValueError:
                            cur = {}
                        cur = {k: v for k, v in cur.items() if k in ("widthpx",)}  # ширину строки сохраняем, остальное — из стиля
                        cur["styleid"] = sid
                        c.call("update_record", dict(base, tab="settings", fields={field: json.dumps(cur, ensure_ascii=False)}))
                    res = {"content": [{"type": "text", "text": sid}]}
                elif op["tool"] == "copy_fields":  # скопировать значения полей из одного блока в другой
                    a = sub(op["args"])
                    src = json.loads(c.call("edit_record", {"pageid": a["src_pageid"], "projectid": a["projectid"],
                                                            "recordid": a["src_recordid"], "tab": a["tab"]})["content"][0]["text"])["record"]
                    f = {k: src.get(k, "") for k in a["fields"]}
                    print(f"    {f}")
                    res = c.call("update_record", {"pageid": a["pageid"], "projectid": a["projectid"], "recordid": a["recordid"],
                                                   "tab": a["tab"], "fields": f})
                elif op["tool"] == "set_img":  # загрузить фото и записать ссылку в поле блока
                    a = sub(op["args"])
                    import re as _rx
                    up = c.call("upload_image", {"projectid": a["projectid"], "images": [{"image_url": a["image_url"]}]})
                    utxt = " ".join(x.get("text", "") for x in up.get("content", [])).replace("\\/", "/")
                    m = _rx.search(r"https://static\.tildacdn\.com/[^\"\s\\]+", utxt)
                    if not m:
                        raise RuntimeError(f"upload_image без ссылки: {utxt[:200]}")
                    print(f"    фото: {m.group(0)}")
                    f = {a.get("field", "img"): m.group(0)}
                    if a.get("alt"):
                        f[a.get("alt_field", "img_alt")] = a["alt"]
                    res = c.call("update_record", {"pageid": a["pageid"], "projectid": a["projectid"], "recordid": a["recordid"],
                                                   "tab": "content", "fields": f})
                elif op["tool"] == "card_img":  # загрузить фото и поставить в карточки, где li_title содержит match
                    a = sub(op["args"])
                    import re as _rx
                    if a.get("url"):
                        up = {"content": [{"type": "text", "text": a["url"]}]}
                    else:
                        up = c.call("upload_image", {"projectid": a["projectid"], "images": [{"image_url": a["image_url"]}]})
                    utxt = " ".join(x.get("text", "") for x in up.get("content", []))
                    m = _rx.search(r"https://static\.tildacdn\.com/[^\"\s\\]+", utxt.replace("\\/", "/"))
                    if not m:
                        raise RuntimeError(f"upload_image без ссылки: {utxt[:200]}")
                    url = m.group(0)
                    print(f"    фото: {url}")
                    for pg, rid, match in a["targets"]:
                        base = {"pageid": pg, "projectid": a["projectid"], "recordid": rid}
                        rec = json.loads(c.call("edit_record", dict(base, tab="content"))["content"][0]["text"])["record"]
                        done = 0
                        for k, v in rec.items():
                            if isinstance(v, str) and v.lstrip().startswith("[") and "li_title" in v:
                                lst = json.loads(v)
                                for it in lst:
                                    if match in it.get("li_title", "").replace("&nbsp;", " ").replace("\u00a0", " "):
                                        it["li_img"] = url; it["li_imgalt"] = a.get("alt", ""); done += 1
                                if done:
                                    c.call("update_record", dict(base, tab="content", fields={k: json.dumps(lst, ensure_ascii=False)}))
                        if done != 1:
                            raise RuntimeError(f"{rid}: карточек с «{match}» — {done}")
                    res = {"content": [{"type": "text", "text": url}]}
                elif op["tool"] == "page_texts":  # все тексты своих блоков страницы -> page_texts_<id>.md
                    a = sub(op["args"])
                    import re as _re, html as _h
                    pg = {"pageid": a["pageid"], "projectid": a["projectid"]}
                    cur = c.call("get_page_records", pg)
                    recs = json.loads(" ".join(x.get("text", "") for x in cur.get("content", [])))
                    if isinstance(recs, dict):
                        recs = recs.get("records") or recs.get("items") or list(recs.values())[0]
                    out = []
                    def clean(v):
                        v = _re.sub(r"<br\s*/?>", "\n", v)
                        return _h.unescape(_re.sub(r"<[^>]+>", "", v)).strip()
                    for r in recs:
                        if r.get("aliasrecord"):
                            out.append(f"## rec{r['recordid']} — Alias на {r['aliasrecord']}")
                            continue
                        try:
                            e = json.loads(c.call("edit_record", dict(pg, recordid=r["recordid"], tab="content"))["content"][0]["text"])["record"]
                        except Exception as ex:
                            out.append(f"## rec{r['recordid']} — не прочитан"); continue
                        out.append(f"## rec{r['recordid']} tpl{r.get('tplid','')}")
                        for k, v in e.items():
                            if isinstance(v, str) and _re.search(r"[А-Яа-яЁё]", v) and not k.endswith("typo"):
                                if v.lstrip().startswith("[{"):
                                    try:
                                        for it in json.loads(v):
                                            for kk, vv in it.items():
                                                if isinstance(vv, str) and _re.search(r"[А-Яа-яЁё]", vv):
                                                    out.append(f"- {k}.{kk}: {clean(vv)}")
                                        continue
                                    except ValueError:
                                        pass
                                out.append(f"**{k}:** {clean(v)}")
                    fn = os.path.join(OUT, f"page_texts_{a['pageid']}.md")
                    open(fn, "w", encoding="utf-8").write("\n\n".join(out))
                    print(f"    {a['pageid']}: блоков {len(recs)} -> {fn}")
                    res = {"content": [{"type": "text", "text": "ok"}]}
                elif op["tool"] == "page_typograf":  # типограф во всех своих блоках страницы; write=false — только отчёт
                    a = sub(op["args"])
                    sys.path.insert(0, os.path.join(ROOT, "scripts", "arch"))
                    from typograf import typograf, to_entities
                    import re as _re
                    CYR = _re.compile(r"[А-Яа-яЁё]")
                    SKIP = ("link", "url", "img", "alt", "typo", "style", "tag", "anchor", "color", "code", "css", "html")
                    SKIPK = set(a.get("skip_keys", []))
                    def tp(v):
                        return to_entities(typograf(v))
                    def fix_val(k, v):
                        if not isinstance(v, str) or not CYR.search(v) or k in SKIPK or any(s in k.lower() for s in SKIP) or "{{" in v:
                            return v
                        if v.lstrip().startswith("[{"):
                            try:
                                lst = json.loads(v)
                            except ValueError:
                                return v
                            for it in lst:
                                if isinstance(it, dict):
                                    for kk, vv in list(it.items()):
                                        it[kk] = fix_val(kk, vv)
                            nv = json.dumps(lst, ensure_ascii=False)
                            return nv if nv != v and json.loads(nv) != json.loads(v) else v
                        if v.lstrip().startswith("{"):
                            return v
                        return tp(v)
                    pg = {"pageid": a["pageid"], "projectid": a["projectid"]}
                    cur = c.call("get_page_records", pg)
                    save(f"typograf_recs_{a['pageid']}.json", cur)
                    raw = " ".join(x.get("text", "") for x in cur.get("content", []))
                    try:
                        recs = json.loads(raw)
                    except ValueError:
                        raise RuntimeError(f"get_page_records не JSON: {raw[:120]!r}")
                    if isinstance(recs, dict):
                        recs = recs.get("records") or recs.get("items") or list(recs.values())[0]
                    report, aliases, errors = [], [], []
                    for r in recs:
                        if r.get("aliasrecord"):
                            aliases.append(str(r["aliasrecord"]))
                            continue
                        if str(r.get("off", "")) == "y":
                            continue
                        base = dict(pg, recordid=r["recordid"])
                        er = c.call("edit_record", dict(base, tab="content"))
                        try:
                            e = json.loads(er["content"][0]["text"])
                        except (ValueError, KeyError, IndexError):
                            errors.append({"recordid": r["recordid"], "raw": str(er)[:300]})
                            continue
                        fields = {k: fix_val(k, v) for k, v in e["record"].items()}
                        fields = {k: v for k, v in fields.items() if v != e["record"][k]}
                        if not fields:
                            continue
                        report.append({"recordid": r["recordid"], "tplid": r.get("tplid"),
                                       "fields": {k: [e["record"][k], v] for k, v in fields.items()}})
                        if a.get("write"):
                            c.call("update_record", dict(base, tab="content", fields=fields))
                    save(f"typograf_{'write' if a.get('write') else 'dry'}_{a['pageid']}.json",
                         {"blocks": report, "aliases": aliases, "errors": errors})
                    print(f"    {a['pageid']}: блоков с правкой {len(report)}, полей "
                          f"{sum(len(b['fields']) for b in report)}, Alias пропущено {len(aliases)}, не прочитано {len(errors)}")
                    res = {"content": [{"type": "text", "text": "ok"}]}
                elif op["tool"] == "post_typograf":  # неразрывные пробелы в посте ленты, остальное как было
                    a = sub(op["args"])
                    sys.path.insert(0, os.path.join(ROOT, "scripts", "arch"))
                    from typograf import typograf, to_entities
                    base = {"projectid": a["projectid"], "postuid": a["postuid"]}
                    cur = c.call("feeds_get_post", base)
                    save(f"post_before_{a['postuid']}.json", cur)
                    p = json.loads(cur["content"][0]["text"])
                    cf, n = {}, 0
                    for f in p.get("fields", []):
                        lid = str(f["lid"])
                        v = p.get(lid)
                        if v is None:
                            continue
                        if isinstance(v, str) and v.startswith("[{"):  # тело поста: блоки с HTML в "te"
                            bl = json.loads(v)
                            for b in bl:
                                if isinstance(b.get("te"), str):
                                    b["te"] = to_entities(typograf(b["te"]))
                            nv = json.dumps(bl, ensure_ascii=False)
                        elif isinstance(v, str):
                            nv = typograf(v)
                        else:
                            nv = v
                        n += nv != v
                        cf[lid] = nv
                    args = dict(base, title=typograf(p["title"]), visibility=p.get("active", "y"),
                                mediatype=p.get("mediatype", ""), image=p.get("image", ""),
                                imagealt=p.get("imagealt", ""), custom_fields=cf)
                    res = c.call("feeds_update_post", args)
                    print(f"    {a['postuid']}: полей изменено {n + (args['title'] != p['title'])}")
                elif op["tool"] == "list_texts":  # заменить тексты карточек в list, иконки и прочее сохранить
                    a = sub(op["args"])
                    base = {k: a[k] for k in ("pageid", "recordid", "projectid")}
                    cur = json.loads(c.call("edit_record", dict(base, tab="content"))["content"][0]["text"])["record"]
                    lst = json.loads(cur[a.get("field", "list")])
                    if len(lst) != len(a["items"]):
                        raise RuntimeError(f"в блоке {len(lst)} карточек, в пачке {len(a['items'])}")
                    for it, new in zip(lst, a["items"]):
                        for k, v in new.items():
                            if k not in it:
                                raise RuntimeError(f"нет поля {k} в карточке")
                            it[k] = v
                    fields = {a.get("field", "list"): json.dumps(lst, ensure_ascii=False)}
                    fields.update(a.get("also", {}))
                    res = c.call("update_record", dict(base, tab="content", fields=fields))
                elif op["tool"] == "page_settings":  # опись страницы: видимые блоки по порядку + настройки (у Alias — оригинала) -> page_settings_<id>.json
                    a = sub(op["args"])
                    import re as _rp
                    pg = {"pageid": a["pageid"], "projectid": a["projectid"]}
                    recs = json.loads(" ".join(x.get("text", "") for x in c.call("get_page_records", dict(pg, include_html=True)).get("content", [])))
                    if isinstance(recs, dict):
                        recs = recs.get("records") or recs.get("items") or list(recs.values())[0]
                    def rd(pid, rid, tab):
                        return json.loads(c.call("edit_record", {"pageid": int(pid), "projectid": a["projectid"], "recordid": int(rid), "tab": tab})["content"][0]["text"])["record"]
                    rows, nvis = [], 0
                    for n, r in enumerate(recs, 1):
                        h = r.get("html", "") or ""
                        off = str(r.get("off", "")) == "y" or 'off="y"' in h[:400]
                        row = {"n": n, "rec": str(r["recordid"]), "tpl": str(r.get("tplid", "")), "off": off}
                        if off and not a.get("with_hidden"):
                            rows.append(row)
                            continue
                        nvis += 1
                        txt = _rp.sub(r"\s+", " ", _rp.sub(r"<style.*?</style>|<script.*?</script>", " ", h, flags=_rp.S))
                        row["text"] = _rp.sub(r"<[^>]+>", " ", txt).replace("&nbsp;", " ").strip()[:80]
                        try:
                            if r.get("aliasrecord"):
                                al = rd(a["pageid"], r["recordid"], "content")
                                row["alias"] = str(r["aliasrecord"])
                                row["alias_page"] = str(al.get("aliasparentpageid", ""))
                                st = rd(row["alias_page"], r["aliasrecord"], "settings") if row["alias_page"] else {}
                            elif str(r.get("tplid")) == "396":
                                st = {"zero": True}
                            else:
                                st = rd(a["pageid"], r["recordid"], "settings")
                        except Exception as e:
                            st = {"error": str(e)[:150]}
                        row["set"] = {k: v for k, v in st.items() if v not in ("", None, "0") and k not in ("recordid", "pageid", "projectid", "id", "tplid")}
                        rows.append(row)
                    res = {"content": [{"type": "text", "text": f"блоков {len(recs)}, видимых {nvis}"}]}
                    print("   ", save(f"page_settings_{a['pageid']}.json", rows), f"— блоков {len(recs)}, видимых {nvis}")
                elif op["tool"] == "alias_inventory":  # где стоят Alias на оригиналы: все страницы проекта -> CSV (url;pageid;title;rec;original;name;off)
                    a = sub(op["args"])
                    pj = a["projectid"]
                    names = {str(k): v for k, v in a["originals"].items()}
                    pages = json.loads(c.call("get_pages", {"projectid": pj})["content"][0]["text"])
                    rows = []
                    for p_ in pages:
                        if p_.get("trash") or not p_.get("published"):
                            continue
                        try:
                            recs = json.loads(" ".join(x.get("text", "") for x in c.call("get_page_records", {"pageid": int(p_["id"]), "projectid": pj}).get("content", [])))
                        except Exception as e:
                            print(f"    {p_['id']}: {str(e)[:80]}"); continue
                        if isinstance(recs, dict):
                            recs = recs.get("records") or recs.get("items") or list(recs.values())[0]
                        hits = [r for r in recs if str(r.get("aliasrecord") or "") in names]
                        if not hits:
                            continue
                        full = json.loads(" ".join(x.get("text", "") for x in c.call("get_page_records", {"pageid": int(p_["id"]), "projectid": pj, "include_html": True}).get("content", [])))
                        if isinstance(full, dict):
                            full = full.get("records") or full.get("items") or list(full.values())[0]
                        offs = {str(r["recordid"]): (str(r.get("off", "")) == "y" or 'off="y"' in (r.get("html", "") or "")[:400]) for r in full}
                        for r in hits:
                            o = str(r["aliasrecord"])
                            rows.append(["/" + p_.get("alias", p_.get("url", "")), p_["id"], p_.get("title", ""), str(r["recordid"]), o, names[o], "скрыт" if offs.get(str(r["recordid"])) else "виден"])
                    import csv as _csv, io as _io
                    buf = _io.StringIO(); w = _csv.writer(buf, delimiter=";")
                    w.writerow(["url", "pageid", "title", "rec", "original", "name", "off"]); w.writerows(rows)
                    os.makedirs(OUT, exist_ok=True)
                    with open(os.path.join(OUT, a["save"]), "w", encoding="utf-8") as f_:
                        f_.write(buf.getvalue())
                    print(f"    site_v2/sonnet/data/tilda/{a['save']} — страниц с Alias {len({r[1] for r in rows})}, Alias {len(rows)}")
                    res = {"content": [{"type": "text", "text": str(len(rows))}]}
                elif op["tool"] == "find_alias":  # найти на странице Alias на оригинал -> $as
                    a = sub(op["args"])
                    cur = c.call("get_page_records", {"pageid": a["pageid"], "projectid": a["projectid"]})
                    recs = json.loads(" ".join(x.get("text", "") for x in cur.get("content", [])))
                    hit = [r for r in recs if str(r.get("aliasrecord")) == str(a["aliasrecord"])]
                    if len(hit) != 1:
                        raise RuntimeError(f"Alias на {a['aliasrecord']} на странице {a['pageid']}: найдено {len(hit)}")
                    res = {"content": [{"type": "text", "text": json.dumps({"recordid": hit[0]["recordid"]})}]}
                elif op["tool"] == "hide_blocks":  # скрыть блоки: по recordid (records) и по оригиналу Alias (aliases); уже скрытые остаются скрытыми
                    a = sub(op["args"])
                    pg = {"pageid": a["pageid"], "projectid": a["projectid"]}
                    recs = json.loads(" ".join(x.get("text", "") for x in c.call("get_page_records", pg).get("content", [])))
                    todo = []
                    for rid in a.get("records", []):
                        if not any(str(r["recordid"]) == str(rid) for r in recs):
                            print(f"    {rid}: блока на странице нет — пропуск")
                            continue
                        todo.append((rid, int(rid)))
                    for al in a.get("aliases", []):
                        hit = [r for r in recs if str(r.get("aliasrecord")) == str(al)]
                        if not hit:
                            print(f"    Alias на {al}: на странице нет — пропуск")
                        todo += [(al, int(r["recordid"])) for r in hit]
                    done = []
                    for name, rid in todo:
                        for step in (1, 2):  # инструмент — переключатель: вернул n, значит блок был скрыт — переключаем обратно
                            t = " ".join(x.get("text", "") for x in c.call("toggle_page_block_visibility", dict(pg, recordid=rid)).get("content", []))
                            st = re.findall(r'(?<![A-Za-z0-9])[yn](?![A-Za-z0-9])', t)
                            if len(st) != 1:
                                raise RuntimeError(f"{rid}: непонятный ответ переключателя: {t[:150]}")
                            if st[0] == "y":
                                break
                        else:
                            raise RuntimeError(f"{rid}: не удалось скрыть")
                        done.append({"original": str(name), "recordid": rid, "was_hidden": step == 2})
                        print(f"    скрыт {rid} ({name})" + (" — был скрыт и раньше" if step == 2 else ""))
                    res = {"content": [{"type": "text", "text": json.dumps(done)}]}
                elif op["tool"] == "repoint_alias":  # Alias, чей оригинал содержит match в content, перевести на другой оригинал (to)
                    a = sub(op["args"])
                    pg = {"pageid": a["pageid"], "projectid": a["projectid"]}
                    recs = json.loads(" ".join(x.get("text", "") for x in c.call("get_page_records", pg).get("content", [])))
                    hit = []
                    for r in recs:
                        if not r.get("aliasrecord"):
                            continue
                        try:
                            e = c.call("edit_record", {"pageid": a["source_pageid"], "projectid": a["projectid"], "recordid": int(r["aliasrecord"]), "tab": "content"})
                            e = json.loads(e["content"][0]["text"])["record"]
                        except (RuntimeError, ValueError, KeyError):
                            continue  # оригинал на другой странице
                        if str(e.get("pageid")) == str(a["source_pageid"]) and a["match"] in json.dumps(e, ensure_ascii=False).replace("\\/", "/"):
                            hit.append(r)
                    if len(hit) != 1:
                        raise RuntimeError(f"Alias с «{a['match']}» на странице {a['pageid']}: найдено {len(hit)}")
                    print(f"    Alias {hit[0]['recordid']}: {hit[0]['aliasrecord']} -> {a['to']}")
                    res = c.call("update_record", dict(pg, recordid=int(hit[0]["recordid"]), tab="content", fields={"aliasrecord": str(a["to"])}))
                elif op["tool"] == "find_original":  # оригинал со страницы source_pageid, чей Alias стоит на pageid и чей content содержит match -> $as
                    a = sub(op["args"])
                    recs = json.loads(" ".join(x.get("text", "") for x in c.call("get_page_records", {"pageid": a["pageid"], "projectid": a["projectid"]}).get("content", [])))
                    hit = []
                    for al in sorted({str(r["aliasrecord"]) for r in recs if r.get("aliasrecord")}):
                        try:
                            e = c.call("edit_record", {"pageid": a["source_pageid"], "projectid": a["projectid"], "recordid": int(al), "tab": "content"})
                            e = json.loads(e["content"][0]["text"])["record"]
                        except (RuntimeError, ValueError, KeyError):
                            continue  # оригинал на другой странице
                        if str(e.get("pageid")) == str(a["source_pageid"]) and a["match"] in json.dumps(e, ensure_ascii=False).replace("\\/", "/"):
                            hit.append(al)
                    if len(hit) != 1:
                        raise RuntimeError(f"оригинал с «{a['match']}»: найдено {len(hit)}")
                    res = {"content": [{"type": "text", "text": json.dumps({"recordid": hit[0]})}]}
                elif op["tool"] == "copy_block":  # скопировать блок (содержимое и настройки) на другую страницу перед beforeid -> $as
                    a = sub(op["args"])
                    pj = a["projectid"]
                    rd = lambda pg, rid, tab: json.loads(c.call("edit_record", {"pageid": pg, "projectid": pj, "recordid": rid, "tab": tab})["content"][0]["text"])
                    drop = ("id", "recordid", "pageid", "projectid", "tplid")
                    ct, st = rd(a["src_pageid"], a["src_recordid"], "content"), rd(a["src_pageid"], a["src_recordid"], "settings")
                    tpl = int(ct["record"]["tplid"])
                    recs = json.loads(" ".join(x.get("text", "") for x in c.call("get_page_records", {"pageid": a["pageid"], "projectid": pj}).get("content", [])))
                    if isinstance(recs, dict):
                        recs = recs.get("records") or recs.get("items") or list(recs.values())[0]
                    old_ = [str(r["recordid"]) for r in recs if str(r.get("tplid")) == str(tpl)]
                    if old_ != ([str(a["resume"])] if a.get("resume") else []):  # resume — блок от прерванного запуска: дописать его, второй не создавать
                        raise RuntimeError(f"блоки {tpl} на странице: {old_ or 'нет'}, ждал {a.get('resume') or 'ни одного'}; ничего не записал")
                    cf = {k: v for k, v in ct["record"].items() if k not in drop}
                    for f, old, new in a.get("replace", []):
                        if cf.get(f, "").count(old) != 1:
                            raise RuntimeError(f"{f}: «{old}» найдено {cf.get(f, '').count(old)} раз — ничего не записал")
                        cf[f] = cf[f].replace(old, new)
                    sf = {k: "" for k in st.get("fields", {}) if k not in drop}  # пустое у источника — пустое и в копии, иначе встанет умолчание блока
                    sf.update({k: v for k, v in st["record"].items() if k not in drop})
                    for fs, old, new in a.get("bump", []):  # первое из полей fs, где стоит old, получает new
                        hit = [f for f in fs if str(sf.get(f, "")) == old]
                        print(f"    ширина {', '.join(f'{f}={sf.get(f)!r}' for f in fs)}" + (f" -> {hit[0]}={new}" if hit else " — не менял"))
                        if hit:
                            sf[hit[0]] = new
                    if a.get("resume"):
                        rid = int(a["resume"])
                    else:
                        r0 = c.call("add_record", {"pageid": a["pageid"], "projectid": pj, "tplid": tpl, "beforeid": int(a["beforeid"])})
                        rid = int(re.search(r"\d{6,}", " ".join(x.get("text", "") for x in r0.get("content", []))).group(0))
                    for tab, f in (("content", cf), ("settings", sf)):
                        c.call("update_record", {"pageid": a["pageid"], "projectid": pj, "recordid": rid, "tab": tab, "fields": f})
                    def dec(rec):  # списки Tilda отдаёт строкой JSON с \\uXXXX внутри — раскрыть перед сравнением
                        out = {}
                        for k, v in rec.items():
                            try:
                                out[k] = json.loads(v) if isinstance(v, str) and v.lstrip()[:1] in ("[", "{") else v
                            except ValueError:
                                out[k] = v
                        return json.dumps(out, ensure_ascii=False)
                    back = rd(a["pageid"], rid, "content")["record"]
                    got = dec(back)
                    for m in a.get("must", []):
                        if m not in got:
                            save("copy_block_after.json", {"sent": cf, "got": back})
                            print("    поля источника: " + ", ".join(f"{k}({len(str(v))})" for k, v in cf.items()))
                            print("    поля в блоке:   " + ", ".join(f"{k}({len(str(v))})" for k, v in back.items()))
                            raise RuntimeError(f"в блоке {rid} нет «{m}» — страница не опубликована")
                    print("    проверено в блоке: " + ", ".join(a.get("must", [])))
                    res = {"content": [{"type": "text", "text": json.dumps({"recordid": rid})}]}
                elif op["tool"] == "team_text":  # заменить тексты людей в блоке команды по имени; фото и прочее сохранить
                    a = sub(op["args"])
                    base = {"pageid": a["pageid"], "projectid": a["projectid"], "recordid": a["recordid"]}
                    rec = json.loads(c.call("edit_record", dict(base, tab="content"))["content"][0]["text"])["record"]
                    keys = [k for k, v in rec.items() if isinstance(v, str) and v.lstrip().startswith("[") and "li_persname" in v]
                    if len(keys) != 1:
                        raise RuntimeError(f"список людей не найден: {keys}")
                    lst = json.loads(rec[keys[0]])
                    def one(name):
                        hit = [it for it in lst if it.get("li_persname", "").replace("&nbsp;", " ").strip() == name]
                        if len(hit) != 1:
                            raise RuntimeError(f"«{name}»: найдено {len(hit)}")
                        return hit[0]
                    for name, txt in a.get("texts", {}).items():
                        one(name)["li_text"] = txt
                    import re as _rx
                    for name, url in a.get("images", {}).items():  # фото людей: загрузить в Tilda и поставить в li_img (24.12)
                        it = one(name)
                        up = " ".join(x.get("text", "") for x in c.call("upload_image", {"projectid": a["projectid"], "images": [{"image_url": url}]}).get("content", []))
                        u = _rx.search(r"https://static\.tildacdn\.com/[^\"\s\\]+", up.replace("\\/", "/"))
                        if not u:
                            raise RuntimeError(f"upload_image без ссылки: {up[:200]}")
                        print(f"    {name}: было {it.get('li_img', '')[-40:]} → {u.group(0)}")
                        it["li_img"] = u.group(0)
                    save(a.get("save", "team_text_before.json"), rec)
                    res = c.call("update_record", dict(base, tab="content", fields=dict(a.get("content", {}), **{keys[0]: json.dumps(lst, ensure_ascii=False)})))
                    print(f"    обновлено людей: тексты {len(a.get('texts', {}))}, фото {len(a.get('images', {}))}")
                elif op["tool"] == "team_block":  # блок команды: образец tplid на странице -> после него подпись и блок с нашими людьми
                    a = sub(op["args"])
                    import re as _rx
                    pj, pg = a["projectid"], a["pageid"]
                    js = lambda r: json.loads(" ".join(x.get("text", "") for x in r.get("content", [])))
                    rid_ = lambda r: int(_rx.search(r"\d{6,}", " ".join(x.get("text", "") for x in r.get("content", []))).group(0))
                    recs = js(c.call("get_page_records", {"pageid": pg, "projectid": pj}))
                    if isinstance(recs, dict):
                        recs = recs.get("records") or recs.get("items") or list(recs.values())[0]
                    hit = [r["recordid"] for r in recs if str(r.get("tplid")) == str(a["tplid"])]
                    if len(hit) != 1:
                        raise RuntimeError(f"блоков {a['tplid']} на витрине {len(hit)}, ждал 1: возможно, пачка уже запускалась")
                    rd = lambda tab: js(c.call("edit_record", {"pageid": pg, "projectid": pj, "recordid": hit[0], "tab": tab}))
                    ct, st = rd("content"), rd("settings")
                    save(a["save"], {"content": ct, "settings": st})
                    lists = [(k, v) for k, v in ct["fields"].items() if v.get("type") == "json_list" and "li_img" in v.get("json_fields", [])]
                    if len(lists) != 1:
                        raise RuntimeError(f"не нашёл список людей; поля: {list(ct['fields'])}")
                    key, spec = lists[0]
                    have = spec["json_fields"]
                    print("    поля карточки:", ", ".join(have))
                    print("    настройки:", ", ".join(st["fields"]))
                    fld = {}
                    for what, opts in (("name", ["li_persname", "li_title", "li_name"]), ("role", ["li_persdescr", "li_descr", "li_subtitle"]), ("text", ["li_text", "li_perstext", "li_descr"])):
                        f = [o for o in opts if o in have and o not in fld.values()]
                        if not f:
                            raise RuntimeError(f"нет поля для «{what}» — ничего не записал, пришлите строку «поля карточки»")
                        fld[what] = f[0]
                    items = []
                    for m in a["people"]:
                        up = " ".join(x.get("text", "") for x in c.call("upload_image", {"projectid": pj, "images": [{"image_url": m["image_url"]}]}).get("content", []))
                        u = _rx.search(r"https://static\.tildacdn\.com/[^\"\s\\]+", up.replace("\\/", "/"))
                        if not u:
                            raise RuntimeError(f"upload_image без ссылки: {up[:200]}")
                        it = {fld["name"]: m["name"], fld["role"]: m["role"], fld["text"]: m["text"], "li_img": u.group(0)}
                        for k in ("li_imgalt", "li_img_alt"):
                            if k in have:
                                it[k] = m["name"]
                        items.append(it)
                        print(f"    {m['name']}: {u.group(0)}")
                    lb = rid_(c.call("add_record", {"pageid": pg, "projectid": pj, "tplid": 43, "afterid": int(hit[0])}))
                    c.call("update_record", {"pageid": pg, "projectid": pj, "recordid": lb, "tab": "content", "fields": {"title": a["label"], "descr": ""}})
                    r = rid_(c.call("add_record", {"pageid": pg, "projectid": pj, "tplid": a["tplid"], "afterid": lb}))
                    cf = {k: v for k, v in a["content"].items() if k in ct["fields"]}
                    cf[spec.get("send_key") or key] = json.dumps(items, ensure_ascii=False)
                    c.call("update_record", {"pageid": pg, "projectid": pj, "recordid": r, "tab": "content", "fields": cf})
                    sf = {k: v for k, v in a["settings"].items() if k in st["fields"]}
                    c.call("update_record", {"pageid": pg, "projectid": pj, "recordid": r, "tab": "settings", "fields": sf})
                    print("    нет в блоке:", ", ".join(k for k in list(a["content"]) + list(a["settings"]) if k not in ct["fields"] and k not in st["fields"]) or "—")
                    c.call("publish_page", {"pageid": pg, "projectid": pj})
                    res = {"content": [{"type": "text", "text": json.dumps({"recordid": r})}]}
                    print(f"    блок {r}: https://kv-techno.ru/page{pg}.html#rec{r}")
                elif op["tool"] == "showcase":  # витрина: страница со всеми блоками категорий библиотеки, как есть; перед каждым подпись
                    a = sub(op["args"])
                    import re as _rx
                    def rid_(r):
                        return int(_rx.search(r"\d{6,}", " ".join(x.get("text", "") for x in r.get("content", []))).group(0))
                    pj = a["projectid"]
                    tpl, seen = [], set()
                    for q in [{"category_id": x} for x in a["categories"]] + [{}]:  # пустой запрос — вся библиотека, для extra
                        if not q and not a.get("extra"):
                            continue
                        L = json.loads(c.call("tpls_list", q)["content"][0]["text"])
                        for t in L:
                            tid = str(t["id"])
                            if tid in seen or (not q and tid not in [str(x) for x in a["extra"]]):
                                continue
                            if q and str(t.get("type")) != str(q["category_id"]):
                                continue
                            seen.add(tid); tpl.append(dict(t, _extra=not q))
                    if not [t for t in tpl if not t["_extra"]]:
                        raise RuntimeError("в категории нет блоков — страницу не создаю")
                    lost = [str(x) for x in a.get("extra", []) if str(x) not in seen]
                    if lost:
                        print("    нет в библиотеке:", ", ".join(lost))
                    kind = lambda t: {"": 0, "396": 1, "1370": 2}.get(str(t.get("parenttplid") or ""), 2)
                    tpl.sort(key=kind)  # обычные блоки, потом собранные на Zero Block и Vibe
                    cut = tpl[a.get("limit", 40):]
                    tpl = tpl[:a.get("limit", 40)]
                    pg = rid_(c.call("add_blank_page", {"projectid": pj, "folderid": a["folderid"]}))
                    c.call("update_page_settings", dict({"pageid": pg, "projectid": pj, "title": a["title"], "comment": a["comment"]}, **a.get("page", {})))
                    print(f"    страница {pg}, кандидатов {len(tpl)}")
                    rep, n = [], 0
                    for t in tpl:
                        tid = str(t["id"])
                        name = f"{tid} · {t.get('cod', '')} · {t.get('title', '')}" + ["", " · на Zero Block", " · Vibe"][kind(t)]
                        try:
                            r = rid_(c.call("add_record", {"pageid": pg, "projectid": pj, "tplid": int(tid) if tid.isdigit() else tid}))
                        except Exception as ex:
                            print(f"    — {name}: не добавился ({str(ex)[:80]})"); continue
                        n += 1
                        lb = rid_(c.call("add_record", {"pageid": pg, "projectid": pj, "tplid": 43, "beforeid": r}))
                        c.call("update_record", {"pageid": pg, "projectid": pj, "recordid": lb, "tab": "content",
                                                 "fields": {"title": f"№ {n} · {name}", "descr": ""}})
                        row = {"n": n, "tplid": tid, "cod": t.get("cod"), "title": t.get("title"), "recordid": r}
                        for tab in ("content", "settings"):
                            try:
                                row[tab] = json.loads(c.call("edit_record", {"pageid": pg, "projectid": pj, "recordid": r, "tab": tab})["content"][0]["text"])
                            except Exception:
                                row[tab] = None
                        rep.append(row)
                        print(f"    № {n} · {name}")
                    if cut:
                        print("    не вошли (предел):", ", ".join(f"{t['id']} {t.get('cod', '')}" for t in cut))
                    save(a["save"], rep)
                    res = c.call("publish_page", {"pageid": pg, "projectid": pj})
                    m = _rx.search(r"https?://[^\s\"\\]+", " ".join(x.get("text", "") for x in res.get("content", [])).replace("\\/", "/"))
                    print("    ВИТРИНА:", m.group(0) if m else f"https://kv-techno.ru/page{pg}.html")
                elif op["tool"] == "check_img":  # скачать фото блока с CDN и сверить размер с width x height
                    a = sub(op["args"])
                    e = c.call("edit_record", {"pageid": a["pageid"], "projectid": a["projectid"], "recordid": a["recordid"], "tab": "content"})
                    url = json.loads(e["content"][0]["text"])["record"].get("img", "").replace("\\/", "/")
                    b = subprocess.run(["curl", "-sSL", "--max-time", "60", url], capture_output=True).stdout
                    wh, i_ = None, 2
                    while b[:2] == b"\xff\xd8" and i_ + 9 < len(b) and b[i_] == 0xFF:  # ищем в JPEG заголовок с размером
                        if 0xC0 <= b[i_ + 1] <= 0xCF and b[i_ + 1] not in (0xC4, 0xC8, 0xCC):
                            wh = (int.from_bytes(b[i_ + 7:i_ + 9], "big"), int.from_bytes(b[i_ + 5:i_ + 7], "big"))
                            break
                        i_ += 2 + int.from_bytes(b[i_ + 2:i_ + 4], "big")
                    print(f"    на CDN: {wh}, {len(b) // 1024} КБ")
                    if wh != (a["width"], a["height"]):
                        raise RuntimeError(f"размер фото на CDN {wh}, ждали {a['width']}x{a['height']}: {url}")
                    res = {"content": [{"type": "text", "text": "ok"}]}
                elif op["tool"] == "redirects_add":  # дописать 301, не трогая существующие
                    a = sub(op["args"])
                    cur = c.call("get_redirect_301s", {"projectid": a["projectid"]})
                    save("redirects_before.json", cur)
                    d = json.loads(" ".join(x.get("text", "") for x in cur.get("content", [])))
                    def find(o):
                        if isinstance(o, list) and o and isinstance(o[0], dict) and "url_from" in o[0]:
                            return o
                        if isinstance(o, dict):
                            for v in o.values():
                                r = find(v)
                                if r is not None:
                                    return r
                        return None
                    lst = find(d)
                    if lst is None and a.get("allow_empty") is not True:
                        raise RuntimeError("не понял ответ get_redirect_301s — ничего не записал")
                    lst = lst or []
                    have = {x["url_from"].rstrip("/") for x in lst}
                    for u in a.get("check", []):
                        print("    301", "есть" if u.rstrip("/") in have else "НЕТ", u)
                    new = [x for x in a["add"] if x["url_from"].rstrip("/") not in have]
                    if not new:
                        res = {"content": [{"type": "text", "text": "все уже есть"}]}
                    else:
                        data = [{"url_from": x["url_from"], "url_to": x["url_to"]} for x in lst] + new
                        res = c.call("update_project_redirects_301", {"projectid": a["projectid"], "data": data})
                        print(f"    добавлено {len(new)}, всего {len(data)}")
                elif op["tool"] == "head_remove_rules":  # убрать из head проекта CSS-правила, чей селектор начинается с prefix
                    import re as _re
                    a = sub(op["args"])
                    cur = c.call("get_head_code", {"projectid": a["projectid"]})
                    save("head_before.json", cur)
                    raw = " ".join(x.get("text", "") for x in cur.get("content", []))
                    try:
                        d = json.loads(raw)
                        head = next(v for v in (d.get(k) or (d.get("project") or {}).get(k) for k in ("headcode", "project_headcode", "code", "head")) if isinstance(v, str))
                    except Exception:
                        raise RuntimeError("не понял ответ get_head_code — ничего не записал, ответ в head_before.json")
                    pat = _re.compile(_re.escape(a["prefix"]) + r"[^{}]*\{[^{}]*\}")
                    n = len(pat.findall(head))
                    if n < a.get("expect_min", 1):
                        raise RuntimeError(f"нашёл правил: {n}, ждал не меньше {a.get('expect_min', 1)} — ничего не записал")
                    new_head = pat.sub("", head)
                    new_head = _re.sub(r"@media[^{}]*\{\s*\}", "", new_head)
                    save("head_after.json", {"removed": n, "len_before": len(head), "len_after": len(new_head), "headcode": new_head})
                    res = c.call("update_project_head_code", {"projectid": a["projectid"], "headcode": new_head})
                    res = {"content": [{"type": "text", "text": f"убрано правил: {n}, head {len(head)} → {len(new_head)} знаков"}]}
                elif op["tool"] == "css_remove":  # вырезать из custom.css кусок от start до until (until остаётся)
                    a = sub(op["args"])
                    cur = c.call("get_project_css_code", {"projectid": a["projectid"]})
                    d = json.loads(" ".join(x.get("text", "") for x in cur.get("content", [])))
                    css = next((v for v in (d.get(k) or (d.get("project") or {}).get(k) for k in ("csscode", "css", "code")) if isinstance(v, str)), None)
                    save("custom_css_before.css.json", cur)
                    if css is None:
                        raise RuntimeError("не понял ответ get_project_css_code — ничего не записал")
                    if css.count(a["start"]) != 1 or css.count(a["until"]) != 1 or css.index(a["start"]) > css.index(a["until"]):
                        raise RuntimeError("start/until не найдены ровно по одному разу в нужном порядке — ничего не записал")
                    i, j = css.index(a["start"]), css.index(a["until"])
                    res = c.call("update_project_css_code", {"projectid": a["projectid"], "csscode": css[:i] + css[j:]})
                elif op["tool"] == "css_append":  # дописать в custom.css, если ещё нет; {{имя}} в css -> recordid из этой пачки
                    a = sub(op["args"])
                    for k_, v_ in ids.items():
                        a["css"] = a["css"].replace("{{" + k_ + "}}", str(v_))
                    if "{{" in a["css"]:
                        raise RuntimeError("в css осталось неподставленное {{имя}}")
                    cur = c.call("get_project_css_code", {"projectid": a["projectid"]})
                    txt0 = " ".join(x.get("text", "") for x in cur.get("content", []))
                    css = None
                    try:
                        d = json.loads(txt0)
                        for k in ("csscode", "css", "code"):
                            v = d.get(k) if isinstance(d, dict) else None
                            if v is None and isinstance(d, dict) and isinstance(d.get("project"), dict):
                                v = d["project"].get(k)
                            if isinstance(v, str):
                                css = v
                                break
                    except ValueError:
                        pass
                    if css is None:
                        save("custom_css_before.css.json", cur)
                        raise RuntimeError("не понял ответ get_project_css_code — ничего не записал, ответ в data/tilda/custom_css_before.css.json")
                    save("custom_css_before.css.json", cur)
                    if a["marker"] in css:
                        res = {"content": [{"type": "text", "text": "уже есть"}]}
                    else:
                        res = c.call("update_project_css_code", {"projectid": a["projectid"], "csscode": css.rstrip() + "\n\n" + a["css"] + "\n"})
                else:
                    res = c.call(op["tool"], sub(op.get("args", {})))
            except Exception as e:
                log.append({"n": i, "tool": op["tool"], "error": str(e)})
                print(f"{i}/{len(ops)} {op['tool']} ОШИБКА: {e}")
                print("Стоп. Лог:", save("run_log.json", log))
                sys.exit(1)
            log.append({"n": i, "tool": op["tool"], "ok": True, "sec": round(time.time() - t0, 1)})
            print(f"{i}/{len(ops)} {op['tool']} ok")
            if op.get("save"):
                save(op["save"], res)
            txt = " ".join(c.get("text", "") for c in res.get("content", []))
            if op.get("expect"):
                import re as _re
                txt = _re.sub(r'\\+u([0-9a-fA-F]{4})', lambda m: chr(int(m.group(1), 16)), txt)
            if op.get("expect") and op["expect"] not in txt:
                print(f"{i}/{len(ops)} {op['tool']} НЕОЖИДАННЫЙ ОТВЕТ: {txt[:200]}")
                log.append({"n": i, "tool": op["tool"], "unexpected": txt[:500]})
                print("Стоп. Лог:", save("run_log.json", log))
                sys.exit(1)
            if op.get("as"):
                import re
                m = (re.search(r'"?recordid"?\s*[:=]\s*"?(\d{6,})', txt) or re.search(r'"?(?:postuid|uid)"?\s*[:=]\s*"?([A-Za-z0-9]{6,})', txt)
                     or re.search(r'(\d{9,})', txt))
                if not m:
                    print(f"{i}/{len(ops)} {op['tool']} нет recordid в ответе: {txt[:200]}")
                    print("Стоп. Лог:", save("run_log.json", log))
                    sys.exit(1)
                ids[op["as"]] = int(m.group(1)) if m.group(1).isdigit() else m.group(1)
                log[-1]["recordid"] = ids[op["as"]]
                print("    новый блок", op["as"], "=", ids[op["as"]])
            if op.get("show"):
                print("   ", txt[:200])
        print("Готово. Лог:", save("run_log.json", log))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
