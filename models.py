
import random
from abc import ABC, abstractmethod
from uuid import uuid4


ANIMAIS = [
    ("lobo", "loba"),
    ("raposo", "raposa"),
    ("urso", "ursa"),
    ("gato", "gata"),
    ("coelho", "coelha"),
    ("leão", "leoa"),
    ("pato", "pata"),
    ("arara", "arara"),
    ("capivara", "capivara"),
    ("coruja", "coruja"),
    ("raposa", "raposa"),
    ("onça", "onça")
]

ADJETIVOS = [
    ("ansioso", "ansiosa"),
    ("curioso", "curiosa"),
    ("melancólico", "melancólica"),
    ("corajoso", "corajosa"),
    ("sonhador", "sonhadora"),
    ("sensível", "sensível"),
    ("esperançoso", "esperançosa"),
    ("tranquilo", "tranquila"),
    ("criativo", "criativa"),
    ("livre", "livre"),
    ("acolhedor", "acolhedora"),
    ("resiliente", "resiliente")
]


def gerar_apelido():
    genero = random.randrange(2)
    animal = random.choice(ANIMAIS)[genero]
    adjetivo = random.choice(ADJETIVOS)[genero]

    return f"{animal.capitalize()} {adjetivo}"


class Usuario(ABC):
    def __init__(self, papel):
        self.id_temporario = str(uuid4())
        self.apelido = gerar_apelido()
        self._papel = papel

    @property
    def papel(self):
        return self._papel

    @abstractmethod
    def mensagem_boas_vindas(self):
        pass


class Estudante(Usuario):
    def __init__(self):
        super().__init__("estudante")

    def mensagem_boas_vindas(self):
        return "Você pode falar livremente. Estamos aqui para ouvir."


class Ouvinte(Usuario):
    def __init__(self):
        super().__init__("ouvinte")

    def mensagem_boas_vindas(self):
        return "Sua presença pode fazer a diferença. Escute com carinho."


def criar_usuario(papel):
    if papel == "estudante":
        return Estudante()

    if papel == "ouvinte":
        return Ouvinte()

    raise ValueError("Papel de usuário inválido.")
