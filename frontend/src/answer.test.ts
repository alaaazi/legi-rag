import { expect, it } from "vitest";
import { parseAnswer, parseInline, typography } from "./answer";

it("lit les renvois, le gras et l'italique", () => {
  expect(parseInline("Selon **l'article 9** [1, 3], *sauf* exception")).toEqual([
    "Selon ", { mark: "strong", children: ["l'article 9"] }, " ", { cite: 1 }, { cite: 3 }, ", ",
    { mark: "em", children: ["sauf"] }, " exception",
  ]);
});

it("regroupe les puces et ignore les titres et les traits", () => {
  expect(parseAnswer("## Règle\n\n- un\n- deux\n---\nFin")).toEqual([
    { kind: "paragraph", content: ["Règle"] },
    { kind: "list", items: [["un"], ["deux"]] },
    { kind: "paragraph", content: ["Fin"] },
  ]);
});

it("laisse le HTML d'un modèle à l'état de texte", () => {
  expect(parseInline("<img src=x onerror=alert(1)>")).toEqual(["<img src=x onerror=alert(1)>"]);
});

it("pose les espaces insécables", () => {
  expect(typography("« oui » ; non ?")).toBe("«\u00a0oui\u00a0»\u00a0; non\u00a0?");
});
