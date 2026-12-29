import { describe, expect, it } from "vitest";
import type { Reference } from "./api";
import { annotate, groupOf, referenceVerdict } from "./references";

const reference = (name: string, passage: string, more: Partial<Reference> = {}): Reference => ({
  reference: name, passage, statut: "en_vigueur", a_verifier: false, url: null, detail: null, extrait: null, ...more,
});

describe("annotate", () => {
  it("mène chaque numéro d'une liste à sa propre référence", () => {
    const passage = "articles L. 1232-1 et L. 1235-99 du code du travail";
    const { paragraphs } = annotate(`Vu les ${passage} ;`, [
      reference("article L1232-1 — Code du travail", passage),
      reference("article L1235-99 — Code du travail", passage),
    ]);
    expect(paragraphs[0]!.filter((s) => s.reference !== undefined)).toEqual([
      { text: "L. 1232-1", reference: 0 },
      { text: "L. 1235-99", reference: 1 },
    ]);
  });

  it("ne confond pas un numéro avec le début d'un autre", () => {
    const passage = "articles 12 et 12-1 du code civil";
    const { paragraphs } = annotate(passage, [
      reference("article 12 — Code civil", passage),
      reference("article 12-1 — Code civil", passage),
    ]);
    expect(paragraphs[0]!.filter((s) => s.reference !== undefined).map((s) => s.text)).toEqual(["12", "12-1"]);
  });

  it("retrouve un pourvoi écrit avec d'autres espaces", () => {
    const { paragraphs } = annotate("Cass., n° 18 - 84 570", [reference("pourvoi n° 18-84.570", "n° 18-84.570")]);
    expect(paragraphs[0]).toContainEqual({ text: "18 - 84 570", reference: 0 });
  });

  it("garde tout le texte, et signale une référence coupée par un saut de ligne", () => {
    const text = "Vu l'article 9\ndu code civil ;";
    const { paragraphs, unplaced } = annotate(text, [reference("article 9 — Code civil", "article 9 du code civil")]);
    expect(paragraphs.map((p) => p.map((s) => s.text).join("")).join("\n")).toBe(text);
    expect(unplaced).toEqual([0]);
  });
});

it("classe une référence et écrit sa date en français", () => {
  const ending = reference("article 63", "article 63", {
    statut: "fin_programmee", a_verifier: true, detail: "jusqu'au 2029-01-01",
  });
  expect(groupOf(ending)).toBe("review");
  expect(referenceVerdict(ending)).toBe("Fin de validité programmée, jusqu'au 01/01/2029");
  expect(groupOf(reference("a", "a", { statut: "texte_non_indexe" }))).toBe("unknown");
});
