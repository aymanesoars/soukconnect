"""Évalue la recherche de l'assistant sur le jeu de questions de référence."""

import json
import sys
from pathlib import Path

from soukconnect.assistant import AssistantClient, evaluer

DONNEES = Path("donnees")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    assistant = AssistantClient.depuis_dossier(DONNEES / "faq")
    cas = json.loads((DONNEES / "eval_assistant.json").read_text(encoding="utf-8"))
    for exemple in cas:
        resultats = assistant.rechercher(exemple["question"])
        obtenues = [f"{passage.source} › {passage.titre}" for passage, _ in resultats]
        if obtenues and obtenues[0] == exemple["source"]:
            verdict = "1er"
        elif exemple["source"] in obtenues:
            verdict = "top3"
        else:
            verdict = "RATÉ"
        premiere = obtenues[0] if obtenues else "aucun passage"
        print(f"[{verdict}] {exemple['question']} -> {premiere}")
    scores = evaluer(assistant, cas)
    print(f"\nhit@1 = {scores['hit@1']:.0%}   hit@3 = {scores['hit@3']:.0%}   ({len(cas)} cas)")


if __name__ == "__main__":
    main()
