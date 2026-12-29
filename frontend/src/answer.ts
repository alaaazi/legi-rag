/** Lit le texte d'un modèle : paragraphes, listes, gras, italique et renvois [n]. Tout le reste reste du texte. */

/** Espaces insécables du français : ni « ; » ni guillemet ne se retrouve seul en bout de ligne. */
export const typography = (text: string) => text.replace(/ (?=[;:?!»%€])/g, "\u00a0").replace(/« /g, "«\u00a0");

export type Inline = string | { cite: number } | { mark: "strong" | "em"; children: Inline[] };
export type Block = { kind: "paragraph"; content: Inline[] } | { kind: "list"; items: Inline[][] };

export function parseInline(text: string): Inline[] {
  return text
    .split(/(\*\*[^*]+\*\*|\*[^*\s][^*]*\*|\[\d+(?:\s*[,;]\s*\d+)*\])/)
    .filter(Boolean)
    .flatMap((piece): Inline[] => {
      if (/^\[\d/.test(piece)) return (piece.match(/\d+/g) ?? []).map((n) => ({ cite: Number(n) }));
      const marked = /^(\*{1,2})([^*]+)\1$/.exec(piece);
      if (!marked) return [piece];
      return [{ mark: marked[1] === "**" ? "strong" : "em", children: parseInline(marked[2]!) }];
    });
}

export function parseAnswer(text: string): Block[] {
  const blocks: Block[] = [];
  let list: Inline[][] | null = null;
  for (const line of text.split("\n").map((l) => l.trim())) {
    const item = /^[-*•]\s+(.*)$/.exec(line)?.[1];
    if (item !== undefined) {
      if (!list) blocks.push({ kind: "list", items: (list = []) });
      list.push(parseInline(item));
      continue;
    }
    list = null;
    if (line && !/^-{3,}$/.test(line)) {
      blocks.push({ kind: "paragraph", content: parseInline(line.replace(/^#+\s*/, "")) });
    }
  }
  return blocks;
}
