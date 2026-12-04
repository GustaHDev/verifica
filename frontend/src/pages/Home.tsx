import { useState, type FormEvent } from "react";
import { useNavigate } from "react-router-dom";
import { useAuthContext } from "../contexts/AuthContext";
import { criarAvaliacao } from "../lib/api";
import { salvarAvaliacaoLocal } from "../lib/localHistory";
import type { AvaliacaoCreate } from "../types";

const ANO_MIN = 1980;
const ANO_MAX = new Date().getFullYear() + 1;
const KM_MAX = 999_999;
const CONDICAO_MAX = 1000;

export default function Home() {
  const { user } = useAuthContext();
  const navigate = useNavigate();

  const [form, setForm] = useState<AvaliacaoCreate>({
    marca: "",
    modelo: "",
    ano: new Date().getFullYear(),
    km: 0,
    condicao: "",
    preco: null,
  });
  const [loading, setLoading] = useState(false);
  const [erro, setErro] = useState("");
  function handleChange(e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement | HTMLSelectElement>) {
    const { name, value } = e.target;
    setForm((prev) => ({
      ...prev,
      [name]: name === "ano" || name === "km" ? Number(value) : name === "preco" ? (value === "" ? null : Number(value)) : value,
    }));
  }

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    setErro("");
    setLoading(true);

    try {
      if (!form.marca.trim() || !form.modelo.trim() || !form.condicao.trim()) {
        throw new Error("Preencha todos os campos obrigatórios.");
      }
      if (form.marca.length > 50) {
        throw new Error("Marca deve ter no máximo 50 caracteres.");
      }
      if (form.modelo.length > 80) {
        throw new Error("Modelo deve ter no máximo 80 caracteres.");
      }
      if (form.ano < ANO_MIN || form.ano > ANO_MAX) {
        throw new Error(`Ano deve ser entre ${ANO_MIN} e ${ANO_MAX}.`);
      }
      if (form.km < 0 || form.km > KM_MAX) {
        throw new Error(`Quilometragem deve ser entre 0 e ${KM_MAX.toLocaleString()}.`);
      }
      if (form.condicao.length > CONDICAO_MAX) {
        throw new Error(`Descrição da condição muito longa (máximo ${CONDICAO_MAX} caracteres).`);
      }
      if (form.preco !== null && form.preco <= 0) {
        throw new Error("Preço deve ser maior que zero.");
      }

      const avaliacao = await criarAvaliacao(form);
      if (!user) {
        salvarAvaliacaoLocal(avaliacao);
      }
      navigate(`/resultado/${avaliacao.id}`);
    } catch (err) {
      setErro(err instanceof Error ? err.message : "Erro inesperado");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="page-home">
      <section className="hero-section">
        <h1>Descubra se o preco e justo</h1>
        <p className="hero-subtitle">
          Avalie o preco de um carro usado com base na tabela FIPE, condicao do veiculo e problemas conhecidos.
        </p>
      </section>

      <form onSubmit={handleSubmit} className="avaliacao-form">
        <div className="form-grid">
          <div className="form-group">
            <label htmlFor="marca">Marca *</label>
            <input
              id="marca"
              name="marca"
              type="text"
              placeholder="Ex: Volkswagen"
              maxLength={50}
              value={form.marca}
              onChange={handleChange}
              required
            />
          </div>

          <div className="form-group">
            <label htmlFor="modelo">Modelo *</label>
            <input
              id="modelo"
              name="modelo"
              type="text"
              placeholder="Ex: Gol"
              maxLength={80}
              value={form.modelo}
              onChange={handleChange}
              required
            />
          </div>

          <div className="form-group">
            <label htmlFor="ano">Ano *</label>
            <input
              id="ano"
              name="ano"
              type="number"
              min={ANO_MIN}
              max={ANO_MAX}
              value={form.ano}
              onChange={handleChange}
              required
            />
          </div>

          <div className="form-group">
            <label htmlFor="km">Quilometragem *</label>
            <input
              id="km"
              name="km"
              type="number"
              min={0}
              max={KM_MAX}
              placeholder="Ex: 50000"
              value={form.km || ""}
              onChange={handleChange}
              required
            />
          </div>

          <div className="form-group form-group-full">
            <label htmlFor="condicao">Condicao do veiculo *</label>
            <textarea
              id="condicao"
              name="condicao"
              placeholder="Descreva a condicao do veiculo: estado da pintura, pneus, motor, historico de acidentes, modificacoes, etc."
              maxLength={CONDICAO_MAX}
              value={form.condicao}
              onChange={handleChange}
              rows={3}
              required
            />
          </div>

          <div className="form-group form-group-full">
            <label htmlFor="preco">Preco pedido (opcional)</label>
            <input
              id="preco"
              name="preco"
              type="number"
              min={1}
              step={0.01}
              placeholder="Deixe em branco para receber uma sugestao de preco"
              value={form.preco ?? ""}
              onChange={handleChange}
            />
            <span className="form-hint">
              Se informar um preco, o sistema avalia se e justo. Sem preco, sugere um valor.
            </span>
          </div>
        </div>

        {erro && <div className="form-erro">{erro}</div>}

        <button type="submit" className="btn-primary" disabled={loading}>
          {loading ? "Analisando..." : "Avaliar Veiculo"}
        </button>

        {!user && (
          <p className="form-note">
            <a href="/login">Faca login</a> para salvar suas avaliacoes no historico.
          </p>
        )}
      </form>

    </div>
  );
}
