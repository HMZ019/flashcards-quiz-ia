"""Flashcards em HTML que viram ao clicar, sem JavaScript."""

from html import escape

CSS = """
<style>
.fichas { display: grid; gap: 16px;
  grid-template-columns: repeat(auto-fill, minmax(210px, 1fr)); }
.ficha { display: grid; perspective: 900px; cursor: pointer; }
.ficha input { position: absolute; opacity: 0; width: 1px; height: 1px; }
.giro { display: grid; transform-style: preserve-3d; transition: transform .5s;
  border-radius: 12px; }
.ficha input:checked + .giro { transform: rotateY(180deg); }
.ficha input:focus-visible + .giro { outline: 2px solid #C4B5FD; outline-offset: 3px; }
.face { grid-area: 1 / 1; display: flex; flex-direction: column; gap: 12px;
  min-height: 210px; padding: 16px; border-radius: 12px;
  backface-visibility: hidden; overflow-wrap: anywhere; }
.frente { background: #1F1C2E; border: 1px solid #38324F; }
.verso { transform: rotateY(180deg); color: #fff; line-height: 28px;
  background: repeating-linear-gradient(#5B34C9 0 27px, #7455D6 27px 28px); }
.texto { margin: auto 0; text-align: center; }
.frente .texto { font-family: Georgia, serif; font-size: 1.2rem; line-height: 1.4; }
.dica { display: flex; justify-content: space-between; font-size: .8rem; opacity: .7; }
@media (prefers-reduced-motion: reduce) { .giro { transition: none; } }
</style>
"""


def cartoes_html(flashcards) -> str:
    total = len(flashcards)
    fichas = "".join(
        f'<label class="ficha"><input type="checkbox"><div class="giro">'
        f'<div class="face frente"><div class="dica"><span>Pergunta</span>'
        f"<span>{numero} de {total}</span></div>"
        f'<div class="texto">{escape(cartao.pergunta)}</div>'
        f'<div class="dica">Clique para virar</div></div>'
        f'<div class="face verso"><div class="dica">Resposta</div>'
        f'<div class="texto">{escape(cartao.resposta)}</div></div>'
        f"</div></label>"
        for numero, cartao in enumerate(flashcards, 1)
    )
    return f'{CSS}<div class="fichas">{fichas}</div>'
