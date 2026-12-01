import type { AvaliacaoOut } from "../types";

const STORAGE_KEY = "verificador_historico_anonimo";

export function salvarAvaliacaoLocal(avaliacao: AvaliacaoOut): void {
  try {
    const historico = obterHistoricoLocal();
    historico.unshift(avaliacao);
    localStorage.setItem(STORAGE_KEY, JSON.stringify(historico));
  } catch {
    // localStorage indisponível (janela privada, storage bloqueado)
  }
}

export function obterHistoricoLocal(): AvaliacaoOut[] {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (!raw) return [];
    return JSON.parse(raw);
  } catch {
    return [];
  }
}

export function limparHistoricoLocal(): void {
  try {
    localStorage.removeItem(STORAGE_KEY);
  } catch {
    // noop
  }
}
