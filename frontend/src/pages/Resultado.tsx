import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { useAuthContext } from "../contexts/AuthContext";
import { obterAvaliacao } from "../lib/api";
import type { AvaliacaoOut } from "../types";
import ResultadoCard from "../components/ResultadoCard";

export default function Resultado() {
  const { id } = useParams<{ id: string }>();
  const { user } = useAuthContext();
  const [avaliacao, setAvaliacao] = useState<AvaliacaoOut | null>(null);
  const [erro, setErro] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!id) return;
    obterAvaliacao(id)
      .then(setAvaliacao)
      .catch((err) => setErro(err.message))
      .finally(() => setLoading(false));
  }, [id]);

  if (loading) return <div className="loading">Carregando resultado...</div>;
  if (erro) return <div className="page-erro">{erro}</div>;
  if (!avaliacao) return <div className="page-erro">Avaliacao nao encontrada.</div>;

  return (
    <div className="page-resultado">
      <Link to="/" className="voltar-link">
        &larr; Nova avaliacao
      </Link>
      <ResultadoCard avaliacao={avaliacao} />
      {user ? (
        <Link to="/historico" className="btn-secondary">
          Ver historico
        </Link>
      ) : (
        <p className="form-note">
          <a href="/login">Faca login</a> para salvar suas avaliacoes no historico.
        </p>
      )}
    </div>
  );
}
