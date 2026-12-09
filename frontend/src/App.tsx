import { Link, Route, Routes } from "react-router";

import { HomePage } from "./pages/HomePage";
import { PlaceholderPage } from "./pages/PlaceholderPage";

export function App() {
  return (
    <>
      <header className="shell-header">
        <Link to="/" className="logo">
          Jabber.ru
        </Link>
      </header>
      <main className="shell-main">
        <Routes>
          <Route path="/" element={<HomePage />} />
          <Route path="/register" element={<PlaceholderPage title="Регистрация" />} />
          <Route path="/login" element={<PlaceholderPage title="Вход" />} />
          <Route path="/recover" element={<PlaceholderPage title="Восстановление пароля" />} />
          <Route path="*" element={<PlaceholderPage title="Страница не найдена" />} />
        </Routes>
      </main>
    </>
  );
}
