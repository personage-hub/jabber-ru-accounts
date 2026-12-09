import { ApiError, GENERIC_ERROR, apiRequest } from "./api";

function mockFetch(status: number, body: unknown) {
  vi.stubGlobal("fetch", vi.fn(async () => new Response(JSON.stringify(body), { status })));
}

afterEach(() => vi.unstubAllGlobals());

test("ошибка сервера превращается в понятное сообщение", async () => {
  mockFetch(500, { detail: "stack trace", incident_id: "abc" });
  await expect(apiRequest("/api/x")).rejects.toMatchObject({
    message: GENERIC_ERROR,
    incidentId: "abc",
  });
});

test("ошибка клиента показывает текст от бэкенда", async () => {
  mockFetch(400, { detail: "Неверная капча" });
  await expect(apiRequest("/api/x")).rejects.toBeInstanceOf(ApiError);
  await expect(apiRequest("/api/x")).rejects.toThrow("Неверная капча");
});
