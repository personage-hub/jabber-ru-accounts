import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router";

import { App } from "./App";

test("главная показывает регистрацию, вход и восстановление", () => {
  render(
    <MemoryRouter>
      <App />
    </MemoryRouter>,
  );
  expect(screen.getByRole("link", { name: "Регистрация" })).toHaveAttribute("href", "/register");
  expect(screen.getByRole("link", { name: "Вход" })).toHaveAttribute("href", "/login");
  expect(screen.getByRole("link", { name: "Забыли пароль?" })).toHaveAttribute("href", "/recover");
});
