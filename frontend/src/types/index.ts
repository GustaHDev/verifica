export interface AvaliacaoCreate {
  marca: string;
  modelo: string;
  ano: number;
  km: number;
  condicao: string;
  preco?: number | null;
}

export interface AvaliacaoOut {
  id: string;
  marca: string;
  modelo: string;
  ano: number;
  km: number;
  condicao: string;
  preco: number | null;
  preco_fipe: number;
  preco_ajustado: number;
  veredito: string;
  criado_em: string;
}

export interface UsuarioOut {
  id: string;
  nome: string | null;
  plano: "free" | "premium";
  criado_em: string;
}

export interface UsuarioUpdate {
  nome: string;
}
