import { supabase } from "./supabase";
import type { AvaliacaoCreate, AvaliacaoOut, UsuarioOut, UsuarioUpdate } from "../types";

const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

async function getAuthHeaders(): Promise<Record<string, string>> {
  const { data } = await supabase.auth.getSession();
  const token = data.session?.access_token;
  if (!token) throw new Error("Usuário não autenticado");
  return {
    Authorization: `Bearer ${token}`,
    "Content-Type": "application/json",
  };
}

async function getOptionalAuthHeaders(): Promise<Record<string, string>> {
  const headers: Record<string, string> = { "Content-Type": "application/json" };
  try {
    const { data } = await supabase.auth.getSession();
    const token = data.session?.access_token;
    if (token) {
      headers["Authorization"] = `Bearer ${token}`;
    }
  } catch {
    // sem auth — continua como anônimo
  }
  return headers;
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const headers = await getAuthHeaders();
  const res = await fetch(`${API_URL}${path}`, {
    ...options,
    headers: { ...headers, ...options.headers },
  });
  if (!res.ok) {
    const body = await res.json().catch(() => null);
    const detail = body?.detail || `Erro ${res.status}`;
    throw new Error(detail);
  }
  return res.json();
}

async function requestOptionalAuth<T>(path: string, options: RequestInit = {}): Promise<T> {
  const headers = await getOptionalAuthHeaders();
  const res = await fetch(`${API_URL}${path}`, {
    ...options,
    headers: { ...headers, ...options.headers },
  });
  if (!res.ok) {
    const body = await res.json().catch(() => null);
    const detail = body?.detail || `Erro ${res.status}`;
    throw new Error(detail);
  }
  return res.json();
}

export async function criarAvaliacao(dados: AvaliacaoCreate): Promise<AvaliacaoOut> {
  const idempotencyKey = crypto.randomUUID();
  return requestOptionalAuth<AvaliacaoOut>("/avaliacoes", {
    method: "POST",
    body: JSON.stringify(dados),
    headers: { "idempotency-key": idempotencyKey },
  });
}

export async function listarAvaliacoes(): Promise<AvaliacaoOut[]> {
  return request<AvaliacaoOut[]>("/avaliacoes");
}

export async function obterAvaliacao(id: string): Promise<AvaliacaoOut> {
  return requestOptionalAuth<AvaliacaoOut>(`/avaliacoes/${id}`);
}

export async function obterPerfil(): Promise<UsuarioOut> {
  return request<UsuarioOut>("/usuarios/me");
}

export async function atualizarPerfil(dados: UsuarioUpdate): Promise<UsuarioOut> {
  return request<UsuarioOut>("/usuarios/me", {
    method: "PATCH",
    body: JSON.stringify(dados),
  });
}
