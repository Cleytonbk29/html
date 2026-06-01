let cliques = 0;

function caos() {
  cliques++;

  // Cor aleatória
  const cor = `hsl(${Math.random() * 360}, 70%, 80%)`;
  document.body.style.background = cor;

  // Mensagens
  const frases = [
    "Isso foi legal 😎",
    "Pare… ou continue 😈",
    "JavaScript mandou um abraço 👋",
    "Você clicou de novo 😂",
    "Já deu né? (mentira, clica mais)"
  ];

  document.getElementById("msg").textContent =
    `Cliques: ${cliques} — ${frases[Math.floor(Math.random() * frases.length)]}`;

  // Efeito caos
  if (cliques % 5 === 0) {
    document.body.classList.add("shake");
    setTimeout(() => document.body.classList.remove("shake"), 300);
  }
}
