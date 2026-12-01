import type { AvaliacaoOut } from "../types";

function formatarPreco(valor: number): string {
  return valor.toLocaleString("pt-BR", { style: "currency", currency: "BRL" });
}

function classificarVeredito(veredito: string): "bom" | "alerta" | "ruim" | "neutro" {
  const lower = veredito.toLowerCase();
  if (lower.includes("abaixo") || lower.includes("bom") || lower.includes("justo")) return "bom";
  if (lower.includes("acima") || lower.includes("caro")) return "ruim";
  if (lower.includes("atenção") || lower.includes("atencao")) return "alerta";
  return "neutro";
}

export default function ResultadoCard({ avaliacao }: { avaliacao: AvaliacaoOut }) {
  const classe = classificarVeredito(avaliacao.veredito);

  return (
    <div className="resultado-card">
      <div className="resultado-header">
        <h2>
          {avaliacao.marca} {avaliacao.modelo} {avaliacao.ano}
        </h2>
        <span className="resultado-km">{avaliacao.km.toLocaleString("pt-BR")} km</span>
      </div>

      <div className="resultado-precos">
        <div className="preco-item">
          <span className="preco-label">Preco FIPE</span>
          <span className="preco-valor">{formatarPreco(avaliacao.preco_fipe)}</span>
        </div>
        <div className="preco-item">
          <span className="preco-label">Preco Ajustado</span>
          <span className="preco-valor destaque">{formatarPreco(avaliacao.preco_ajustado)}</span>
        </div>
        {avaliacao.preco != null && (
          <div className="preco-item">
            <span className="preco-label">Preco Pedido</span>
            <span className="preco-valor">{formatarPreco(avaliacao.preco)}</span>
          </div>
        )}
      </div>

      <div className={`veredito veredito-${classe}`}>
        <h3>Veredito</h3>
        <p>{avaliacao.veredito}</p>
      </div>

      {avaliacao.criado_em && (
        <div className="resultado-data">
          {new Date(avaliacao.criado_em).toLocaleDateString("pt-BR", {
            day: "2-digit",
            month: "2-digit",
            year: "numeric",
            hour: "2-digit",
            minute: "2-digit",
          })}
        </div>
      )}
    </div>
  );
}
