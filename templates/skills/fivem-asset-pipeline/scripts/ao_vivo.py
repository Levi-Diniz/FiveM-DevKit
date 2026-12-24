"""Montagem ao vivo no Blender aberto, sem add-on: o usuário assiste cada peça aparecer.

O usuário cola UMA vez no console Python do Blender (Shift+F4 sobre qualquer área):
  import sys; sys.path[:0] = [r"<skill>/scripts", r"<pasta do projeto>"]; import ao_vivo; ao_vivo.ligar(r"<pasta do projeto>")

Depois o agente só grava <pasta>/comando.json; o Blender percebe, recarrega o módulo e roda as etapas:
  {"id": 2, "modulo": "mochila", "etapas": ["corpo", "fitas"], "pausa": 0.3, "cena": "Mochila", "salvar": "Mochila v2.blend"}
Cada etapa é uma função geradora do módulo: cada `yield` atualiza a tela. O resultado (ou o traceback) sai em <pasta>/estado.json.
Trabalha numa cena própria ("cena") para não tocar no que o usuário já tinha. Executa o código da pasta: use só a pasta do projeto.
Desligar: ao_vivo.desligar(), ou fechar o Blender.
"""
import importlib
import json
import os
import sys
import time
import traceback

import bpy

_ativo = None


class _Vivo:
    def __init__(self, pasta):
        self.pasta = pasta
        self.visto = 0
        self.fila = []
        self.gerador = None
        self.cmd = {}

    def _estado(self, **dados):
        with open(os.path.join(self.pasta, "estado.json"), "w", encoding="utf-8") as f:
            json.dump({"id": self.cmd.get("id"), **dados}, f, ensure_ascii=False)

    def _tela(self, texto=None):
        for janela in bpy.context.window_manager.windows:
            for area in janela.screen.areas:
                if area.type == "VIEW_3D":
                    area.header_text_set(texto)
                    area.tag_redraw()

    def _comecar(self):
        with open(os.path.join(self.pasta, "comando.json"), encoding="utf-8") as f:
            self.cmd = json.load(f)
        nome = self.cmd["modulo"]
        self.modulo = importlib.reload(sys.modules[nome]) if nome in sys.modules else importlib.import_module(nome)
        cena = bpy.data.scenes.get(self.cmd["cena"]) or bpy.data.scenes.new(self.cmd["cena"])
        for janela in bpy.context.window_manager.windows:
            janela.scene = cena
        self.fila = list(self.cmd["etapas"])
        self.feitas = []
        self.inicio = time.time()

    def __call__(self):
        if _ativo is not self:
            return None
        try:
            if self.gerador is None and not self.fila:
                caminho = os.path.join(self.pasta, "comando.json")
                if not os.path.exists(caminho) or os.path.getmtime(caminho) == self.visto:
                    return 0.5
                self.visto = os.path.getmtime(caminho)
                self._comecar()
            if self.gerador is None:
                self.feitas.append(self.fila.pop(0))
                self.gerador = getattr(self.modulo, self.feitas[-1])()
            self._tela(f"Ao vivo: {self.feitas[-1]}")
            try:
                next(self.gerador)
                return self.cmd.get("pausa", 0.3)
            except StopIteration:
                self.gerador = None
            if not self.fila:
                self._tela()
                if self.cmd.get("salvar"):
                    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(self.pasta, self.cmd["salvar"]))
                self._estado(ok=True, etapas=self.feitas, segundos=round(time.time() - self.inicio, 1))
        except Exception:
            self.gerador, self.fila = None, []
            self._tela()
            self._estado(ok=False, erro=traceback.format_exc())
        return 0.1


def ligar(pasta):
    global _ativo
    _ativo = _Vivo(os.path.abspath(pasta))
    bpy.app.timers.register(_ativo, first_interval=0.2, persistent=True)
    print("Ao vivo ligado em", _ativo.pasta)


def desligar():
    global _ativo
    _ativo = None
