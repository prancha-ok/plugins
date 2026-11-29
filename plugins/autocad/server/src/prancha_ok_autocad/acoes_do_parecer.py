"""O que o conector pode fazer com um parecer em cada situação, numa tabela só (29/11/2026).

Antes, cada ferramenta decidia sozinha pelo `status` e elas discordavam: o `marcar_parecer` só recusava o "recusado",
então um parecer ainda processando apagava as marcas do desenho (e as letras do terreno), desenhava um quadro vazio e
contava como marcado; o `ver_parecer(aguardar=true)` depois não marcava o parecer pronto. Agora toda ferramenta pergunta
aqui. É só a conferência do conector antes de tocar no desenho ou chamar o backend: o backend continua decidindo (ele
recusa com PARECER_SEM_RESULTADO, PARECER_NAO_AGUARDA_MEDIDAS...), e o que ele recusar vai como erro.

As situações são as do backend (`packages/backend/convex/lib/resultadoDoParecer.ts`): só aprovado, pendente e em revisão
têm resultado do motor (`STATUS_COM_RESULTADO`), com itens, marcas e conta.
"""
from __future__ import annotations

# O parecer com resultado do motor (o STATUS_COM_RESULTADO do backend): só ele tem itens para marcar, ir, responder, rever.
PRONTOS: frozenset[str] = frozenset({"aprovado", "pendente", "em_revisao"})

_PODE: dict[str, frozenset[str]] = {
    # Consultar de novo enquanto o motor trabalha (`_esperar`) e dizer "chame ver_parecer com aguardar=true".
    "esperar": frozenset({"processando"}),
    # A prévia (as medidas lidas e as perguntas) para a pessoa conferir, e a confirmação dela (`confirmar_previa`, e o
    # envio que confirma sozinho quando a prévia não tem nada a conferir).
    "confirmar_previa": frozenset({"aguardando_medidas"}),
    # A tabela do parecer no chat e as marcas no desenho (`marcar_parecer`, e o marcar depois do envio, da prévia, das
    # respostas e da revisão).
    "tabela": PRONTOS,
    "marcar": PRONTOS,
    "ir_para_item": PRONTOS,
    # Um parecer novo da mesma prancha a partir deste: só de um parecer com resultado (as dúvidas e a conferência dele).
    "responder_itens": PRONTOS,
    "rever_medidas": PRONTOS,
}

EVENTOS: frozenset[str] = frozenset(_PODE)


def pode(evento: str, status: str | None) -> bool:
    """O conector pode fazer `evento` com o parecer neste `status`? Situação desconhecida (uma nova do backend): não."""
    if evento not in _PODE:
        raise ValueError(f"Evento desconhecido: {evento}")
    return status in _PODE[evento]
