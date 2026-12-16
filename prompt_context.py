"""Dados da etapa. O estado completo continua disponível para retomada."""
import json


def compact(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"), sort_keys=True)


def focused(role, payload):
    if role not in {
        "researcher", "copywriter", "seo-editor", "art-director",
        "motion-director", "reviewer",
    }:
        return payload
    keys = {"kind", "brief", "decision", "limits", "facts"}
    if role in ("copywriter", "researcher", "seo-editor", "reviewer"):
        keys.add("signals")
    if role in ("copywriter", "art-director", "motion-director"):
        keys.add("assets")
    if role == "copywriter":
        keys.add("recent_titles")
    context = {k: v for k, v in payload.get("context", {}).items() if k in keys}
    previous = payload.get("previous", {})
    if "decision" in context and "strategist" in previous:
        if compact(context["decision"]) == compact(previous["strategist"]):
            del context["decision"]
    return dict(payload, context=context)
