import { useEffect, useRef } from "react";
import { onKeyNeeded } from "../api";
import { Button } from "./ui";

/** Demande la clé quand le serveur en exige une. Elle reste dans l'onglet et disparaît avec lui. */
export function KeyDialog() {
  const dialog = useRef<HTMLDialogElement>(null);
  const input = useRef<HTMLInputElement>(null);
  const answer = useRef<(key: string | null) => void>(() => {});

  useEffect(() => onKeyNeeded(() => new Promise((resolve) => {
    answer.current = resolve;
    if (input.current) input.current.value = "";
    if (dialog.current) dialog.current.returnValue = "";
    dialog.current?.showModal();
  })), []);

  return (
    <dialog
      ref={dialog}
      aria-labelledby="key-title"
      onClose={() => answer.current(dialog.current?.returnValue === "ok" ? (input.current?.value ?? null) : null)}
      className="m-auto w-full max-w-md rounded-lg p-6 text-ink backdrop:bg-ink/50"
    >
      <form method="dialog" className="grid gap-4">
        <h2 id="key-title" className="text-2xl">Clé d'accès</h2>
        <label htmlFor="key" className="text-soft">
          Ce serveur demande une clé. Elle est gardée jusqu'à la fermeture de l'onglet.
        </label>
        <input ref={input} id="key" type="password" autoComplete="off" required
          className="rounded-md border border-soft px-3 py-2" />
        <Button type="submit" value="ok" variant="primary" className="justify-self-start">Utiliser cette clé</Button>
      </form>
    </dialog>
  );
}
