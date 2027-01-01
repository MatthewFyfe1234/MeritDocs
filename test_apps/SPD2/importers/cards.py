"""What a model's hub card (data/llm/llm-training/source/hub/<owner>__<model>.md) records of the work that made it
(2026-12-29, data/llm/CLAIMS.md 17 to 20), read by the importers and the tests alike:

   recipe(text)          a merge's mergekit recipe: {method, base, models [(name, weight or None)], t, normalize}
   coefficients(r)       the share of the merge each parent's weights take under the recipe's arithmetic, {name: share}
   training_record(text) a fine-tune's learning rate, epochs and last validation loss, as its trainer wrote them"""

import re
import statistics as st

DIFF = {"ties", "dare_ties", "della", "task_arithmetic", "breadcrumbs", "breadcrumbs_ties"}
MEAN = {"linear", "della_linear", "dare_linear"}
NORMALISED = DIFF - {"task_arithmetic"}
MODEL = re.compile(r"^\s*-?\s*model:\s*['\"]?([^\s'\"#]+)")
NUMBER = re.compile(r"-?\d+(?:\.\d+)?")
SETTING = r"(-?\d+(?:\.\d+)?(?:e-?\d+)?)"


def recipe(text):
    """{method, base, models [(name, weight or None)], t, normalize} of the card's first block naming a merge method;
       None where it names none."""
    at = text.find("merge_method:")
    if at < 0:
        return None
    start = text.rfind("```", 0, at)
    end = text.find("```", at)
    block = text[start + 3 if start >= 0 else max(0, at - 3000): end if end > 0 else at + 3000].splitlines()
    method = re.search(r"merge_method:\s*([A-Za-z_]+)", text[at:]).group(1).lower()
    base = next((m.group(1) for line in block if (m := re.match(r"^\s*base_model:\s*['\"]?([^\s'\"#]+)", line))), None)
    models, t, in_t = [], [], False
    for line in block:
        m = MODEL.match(line)
        if m:
            if m.group(1) not in [n for n, _ in models]:
                models.append((m.group(1), None))
            in_t = False
            continue
        w = re.match(r"^\s*weight:\s*(-?\d+(?:\.\d+)?)\s*$", line)
        if w and models:
            models[-1] = (models[-1][0], float(w.group(1)))
        if re.match(r"^\s*t:", line):
            in_t = True
            t += [float(x) for x in NUMBER.findall(line.split(":", 1)[1])]
            continue
        if in_t:
            if re.match(r"^\s*(-\s*(filter|value)|value)", line) or line.strip().startswith("["):
                t += [float(x) for x in NUMBER.findall(line.split(":", 1)[-1])]
            elif line.strip() and not line.startswith(" " * 4):
                in_t = False
    normalize = re.search(r"normalize:\s*(true|false)", "\n".join(block), re.I)
    return {"method": method, "base": base, "models": models, "t": st.mean(t) if t else None,
            "normalize": (normalize.group(1).lower() == "true") if normalize else method in NORMALISED}


def coefficients(r):
    """{parent, lower-cased: its share} under the recipe's arithmetic (testing.forecasting.recipes.forecast's, as a
       weighted sum of the parents' scores): slerp (1 - t) the base and t the other; linear and its kin the weights over
       their sum; ties and its kin the base plus each other's weighted difference from it; any other method the plain
       mean. None where fewer than two parents are named."""
    names = [n for n, _ in r["models"]]
    if r["base"] and r["base"] not in names:
        names.append(r["base"])
    if len(names) < 2:
        return None
    m, low = r["method"], lambda n: n.lower()
    if m == "slerp" and r["base"] and r["t"] is not None and len(names) == 2:
        other = next(n for n in names if n != r["base"])
        return {low(r["base"]): 1 - r["t"], low(other): r["t"]}
    if m in MEAN:
        ws = {low(n): (w if w is not None else 1.0) for n, w in r["models"]}
        total = sum(ws.values())
        return {n: w / total for n, w in ws.items()} if total else None
    if m in DIFF and r["base"]:
        others = [(n, w if w is not None else 1.0) for n, w in r["models"] if n != r["base"]]
        if not others:
            return None
        total = (sum(w for _, w in others) if r["normalize"] else 1.0) or 1.0
        out = {low(n): w / total for n, w in others}
        out[low(r["base"])] = 1 - sum(out.values())
        return out
    return {low(n): 1 / len(names) for n in names}


def training_record(text):
    """{learning rate, epochs, loss} as the trainer's card states them, each None where it does not."""
    lr = re.search(r"^- learning_rate:\s*" + SETTING, text, re.M)
    ep = re.search(r"^- num_epochs:\s*" + SETTING, text, re.M)
    loss = None
    at = text.find("Training results")
    if at >= 0:
        rows = [line for line in text[at:].splitlines()[1:40] if line.startswith("|") and not line.startswith("|:")]
        head = [c.strip().lower() for c in rows[0].strip("|").split("|")] if rows else []
        if "validation loss" in head:
            k = head.index("validation loss")
            for line in rows[1:]:
                cells = [c.strip() for c in line.strip("|").split("|")]
                if len(cells) > k and re.fullmatch(SETTING, cells[k]):
                    loss = float(cells[k])
    return {"learning rate": float(lr.group(1)) if lr else None, "epochs": float(ep.group(1)) if ep else None,
            "loss": loss}
