import { Link, Outlet, useNavigate } from "react-router-dom";
import { useAuthContext } from "../contexts/AuthContext";

export default function Layout() {
  const { user, logout } = useAuthContext();
  const navigate = useNavigate();

  async function handleLogout() {
    await logout();
    navigate("/");
  }

  return (
    <div className="layout">
      <header className="navbar">
        <Link to="/" className="logo">
          Verificador de Preco Justo
        </Link>
        <nav className="nav-links">
          <Link to="/">Avaliar</Link>
          {user ? (
            <>
              <Link to="/historico">Historico</Link>
              <Link to="/perfil">Perfil</Link>
              <button onClick={handleLogout} className="btn-link">
                Sair
              </button>
            </>
          ) : (
            <>
              <Link to="/login">Entrar</Link>
              <Link to="/cadastro" className="btn-primary-sm">
                Cadastrar
              </Link>
            </>
          )}
        </nav>
      </header>
      <main className="main-content">
        <Outlet />
      </main>
    </div>
  );
}
