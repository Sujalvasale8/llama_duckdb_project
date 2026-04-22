export async function sendMessage(message: string) {
  const res = await fetch("http://localhost:8000/api/chat", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      messages: [{ role: "user", content: message }],
      language: "en",
      stream: false,
      session_id: "default"
    }),
  });

  return await res.json();
}
