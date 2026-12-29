import { cleanup, render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, beforeEach, expect, it, vi } from "vitest";
import { App } from "./App";

const MODELS = [{ nom: "local", externe: false }, { nom: "distant", externe: true }];
const reply = (modele: string) => ({
  modele, statut: "repondu", answer: "Un mois [1].", references_absentes: [],
  sources: [{ n: 1, texte: "Code de procédure civile", article: "538", url: "https://www.legifrance.gouv.fr/x" }],
});
const REFERENCES = [
  { reference: "article 9 — Code civil", statut: "en_vigueur", a_verifier: false, passage: "article 9 du code civil",
    url: "https://www.legifrance.gouv.fr/9", detail: null, extrait: "Chacun a droit au respect de sa vie privée." },
  { reference: "article 12", statut: "texte_non_precise", a_verifier: true, passage: "article 12",
    url: "javascript:alert(1)", detail: null, extrait: null },
];

type Handler = (body: unknown, init: RequestInit) => unknown;
let routes: Record<string, Handler>;
const json = (data: unknown, status = 200) => new Response(JSON.stringify(data), { status });

beforeEach(() => {
  location.hash = "";
  sessionStorage.clear();
  routes = { "/modeles": () => MODELS };
  vi.stubGlobal("scrollTo", () => {});
  Element.prototype.scrollIntoView = () => {};
  HTMLDialogElement.prototype.showModal = function () { this.open = true; };
  vi.stubGlobal("fetch", async (path: string, init: RequestInit) => {
    const result = await routes[path]!(typeof init.body === "string" ? JSON.parse(init.body) : init.body, init);
    return result instanceof Response ? result : json(result);
  });
});
afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

it("vérifie un projet, relie le texte à la liste et suit les points traités", async () => {
  routes["/references/verifier"] = () => REFERENCES;
  const user = userEvent.setup();
  render(<App />);
  await user.type(screen.getByLabelText("Texte du projet"), "Vu l'article 9 du code civil et l'article 12.");
  await user.click(screen.getByRole("button", { name: "Vérifier les références" }));

  await screen.findByRole("heading", { name: "2 références, 1 à vérifier" });
  await user.click(screen.getByRole("link", { name: "article 9 du code civil" }));
  expect(screen.getByRole("button", { name: /Article 9, Code civil/ }).getAttribute("aria-pressed")).toBe("true");
  await user.click(screen.getByRole("checkbox", { name: "Traité" }));
  screen.getByText("Tous les points sont traités");
  expect(document.querySelector('a[href^="javascript"]')).toBeNull();

  await user.click(screen.getByRole("button", { name: "Modifier le texte" }));
  expect(screen.getByLabelText<HTMLTextAreaElement>("Texte du projet").value).toContain("article 12");
});

it("affiche l'explication du serveur quand un document est refusé", async () => {
  routes["/documents/texte"] = () => json({ detail: "document illisible" }, 422);
  render(<App />);
  await userEvent.upload(screen.getByLabelText("Document Word"), new File(["x"], "projet.docx"));
  expect((await screen.findByRole("alert")).textContent).toBe("Document illisible.");
});

async function writeQuestion() {
  location.hash = "question";
  render(<App />);
  await screen.findByRole("option", { name: /pour comparer/ });
  await userEvent.type(screen.getByLabelText("Votre question"), "Quel délai ?");
}

it("compare deux modèles, et la panne de l'un laisse lire l'autre", async () => {
  routes["/ask"] = (body) =>
    (body as { comparaison: boolean }).comparaison ? json({ detail: "service indisponible" }, 503) : reply("local");
  await writeQuestion();
  screen.getByText("La question reste sur ce serveur.");
  await userEvent.selectOptions(screen.getByLabelText("Rédigé par"), "both");
  screen.getByText(/sera envoyée à un service extérieur/);
  await userEvent.click(screen.getByRole("button", { name: "Rédiger une réponse" }));

  const local = await screen.findByRole("region", { name: "Réponse de local" });
  expect(within(local).getByRole("link", { name: "source 1" })).toBeTruthy();
  const remote = screen.getByRole("region", { name: "Réponse de distant" });
  expect(within(remote).getByRole("alert").textContent).toBe("Service indisponible.");
});

it("arrête une demande sans afficher d'erreur", async () => {
  routes["/ask"] = (_, { signal }) =>
    new Promise((_resolve, reject) => signal!.addEventListener("abort", () => reject(signal!.reason)));
  await writeQuestion();
  await userEvent.click(screen.getByRole("button", { name: "Rédiger une réponse" }));
  await userEvent.click(await screen.findByRole("button", { name: "Arrêter" }));
  await vi.waitFor(() => expect(screen.queryByRole("button", { name: "Arrêter" })).toBeNull());
  expect(screen.queryByRole("alert")).toBeNull();
});

it("demande la clé une fois, puis rejoue l'appel avec elle", async () => {
  routes["/modeles"] = (_, { headers }) =>
    (headers as Record<string, string>)["X-API-Key"] === "cle-de-test" ? MODELS : json({}, 401);
  location.hash = "question";
  render(<App />);
  await userEvent.type(await screen.findByLabelText(/Ce serveur demande une clé/), "cle-de-test");
  const dialog = document.querySelector("dialog")!;
  dialog.returnValue = "ok";
  dialog.dispatchEvent(new Event("close"));
  await screen.findByRole("option", { name: "local" });
});
