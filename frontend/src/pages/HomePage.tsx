import { Link } from "react-router";

/** Главная: регистрация, вход и восстановление доступны с первого экрана. */
export function HomePage() {
  return (
    <section className="home">
      <h1>Бесплатный XMPP-сервер</h1>
      <nav className="actions" aria-label="Действия с аккаунтом">
        <Link to="/register" className="button button-primary">
          Регистрация
        </Link>
        <Link to="/login" className="button">
          Вход
        </Link>
        <Link to="/recover" className="button button-link">
          Забыли пароль?
        </Link>
      </nav>
    </section>
  );
}
