import { useEffect, useState, type FormEvent } from "react";
import { useAuthContext } from "../contexts/AuthContext";
import { obterPerfil, atualizarPerfil } from "../lib/api";
import type { UsuarioOut } from "../types";

export default function Perfil() {
  const { user } = useAuthContext();
  const [perfil, setPerfil] = useState<UsuarioOut | null>(null);
  const [nome, setNome] = useState("");
  const [loading, setLoading] = useState(true);
  const [salvando, setSalvando] = useState(false);
  const [mensagem, setMensagem] = useState("");
  const [erro, setErro] = useState("");

  useEffect(() => {
    obterPerfil()
      .then((p) => {
        setPerfil(p);
        setNome(p.nome ?? "");
      })
      .catch((err) => setErro(err.message))
      .finally(() => setLoading(false));
  }, []);

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    setSalvando(true);
    setMensagem("");
    setErro("");

    try {
      const atualizado = await atualizarPerfil({ nome });
      setPerfil(atualizado);
      setMensagem("Perfil atualizado!");
    } catch (err) {
      setErro(err instanceof Error ? err.message : "Erro ao atualizar");
    } finally {
      setSalvando(false);
    }
  }

  if (loading) return <div className="loading">Carregando perfil...</div>;
  if (erro && !perfil) return <div className="page-erro">{erro}</div>;

  return (
    <div className="page-perfil">
      <h1>Meu Perfil</h1>

      <div className="perfil-info">
        <p>
          <strong>E-mail:</strong> {user?.email}
        </p>
        <p>
          <strong>Plano:</strong>{" "}
          <span className={`plano plano-${perfil?.plano}`}>
            {perfil?.plano === "premium" ? "Premium" : "Gratuito"}
          </span>
        </p>
        <p>
          <strong>Membro desde:</strong>{" "}
          {perfil && new Date(perfil.criado_em).toLocaleDateString("pt-BR")}
        </p>
      </div>

      <form onSubmit={handleSubmit} className="perfil-form">
        <div className="form-group">
          <label htmlFor="nome">Nome</label>
          <input
            id="nome"
            type="text"
            value={nome}
            onChange={(e) => setNome(e.target.value)}
            placeholder="Seu nome"
          />
        </div>

        {erro && <div className="form-erro">{erro}</div>}
        {mensagem && <div className="form-sucesso">{mensagem}</div>}

        <button type="submit" className="btn-primary" disabled={salvando}>
          {salvando ? "Salvando..." : "Salvar"}
        </button>
      </form>
    </div>
  );
}
