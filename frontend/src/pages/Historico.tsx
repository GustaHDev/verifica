import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { listarAvaliacoes } from "../lib/api";
import type { AvaliacaoOut } from "../types";
import ResultadoCard from "../components/ResultadoCard";

function formatarPreco(valor: number): string {
  return valor.toLocaleString("pt-BR", { style: "currency", currency: "BRL" });
}

export default function Historico() {
  const [avaliacoes, setAvaliacoes] = useState<AvaliacaoOut[]>([]);
  const [loading, setLoading] = useState(true);
  const [erro, setErro] = useState("");
  const [expandido, setExpandido] = useState<string | null>(null);

  useEffect(() => {
    listarAvaliacoes()
      .then(setAvaliacoes)
      .catch((err) => setErro(err.message))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <div className="loading">Carregando historico...</div>;
  if (erro) return <div className="page-erro">{erro}</div>;

  return (
    <div className="page-historico">
      <h1>Historico de Avaliacoes</h1>

      {avaliacoes.length === 0 ? (
        <div className="historico-vazio">
          <p>Voce ainda nao fez nenhuma avaliacao.</p>
          <Link to="/" className="btn-primary">
            Avaliar um veiculo
          </Link>
        </div>
      ) : (
        <div className="historico-lista">
          {avaliacoes.map((av) => (
            <div key={av.id} className="historico-item">
              <button
                className="historico-item-header"
                onClick={() => setExpandido(expandido === av.id ? null : av.id)}
              >
                <div className="historico-item-info">
                  <strong>
                    {av.marca} {av.modelo} {av.ano}
                  </strong>
                  <span className="historico-item-preco">
                    {formatarPreco(av.preco_ajustado)}
                  </span>
                </div>
                <span className="historico-item-data">
                  {new Date(av.criado_em).toLocaleDateString("pt-BR")}
                </span>
              </button>
              {expandido === av.id && <ResultadoCard avaliacao={av} />}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
