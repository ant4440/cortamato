import unittest
from datetime import date, time
from types import SimpleNamespace
from typing import cast

import flet as ft

from Controllers.competition_records_controller import CompetitionRecordsController
from Controllers.provas_controller import ProvasController
from Model.competition_records import Classificacao, Escalao
from Model.provas import Prova
from View.competition_records_view import build_classificacoes_view


class ClassificationFilterTests(unittest.TestCase):
    def test_filters_classifications_by_category_and_event_together(self) -> None:
        class PageStub:
            width = 1440
            window = SimpleNamespace(width=1440)

            def update(self) -> None:
                pass

        class CompetitionControllerStub:
            def listar_escaloes(self) -> list[Escalao]:
                return [
                    Escalao(
                        1, 1, "Infantis A Femininos", "F", 2014, 2015, False,
                        "Prova A",
                    ),
                    Escalao(
                        2, 2, "Infantis A Femininos", "F", 2014, 2015, False,
                        "Prova B",
                    ),
                    Escalao(3, 1, "Juvenis", "F", 2010, 2011, False, "Prova A"),
                ]

            def listar_classificacoes(self) -> list[Classificacao]:
                return [
                    Classificacao(
                        1, 1, 1, 1, 1, "Ana", 1001, "Prova A",
                        "Infantis A Femininos",
                    ),
                    Classificacao(
                        2, 2, 2, 2, 1, "Bia", 1002, "Prova B",
                        "Infantis A Femininos",
                    ),
                    Classificacao(
                        3, 3, 1, 3, 1, "Eva", 1003, "Prova A", "Juvenis"
                    ),
                ]

            def eliminar_classificacoes(self, _ids: list[int]) -> None:
                pass

        class ProvasControllerStub:
            def listar_provas(self) -> list[Prova]:
                return [
                    Prova(
                        1,
                        "2025/2026",
                        "Concelho",
                        "Escola",
                        date(2026, 1, 1),
                        time(9),
                        time(12),
                    ),
                    Prova(
                        2,
                        "2025/2026",
                        "Concelho",
                        "Escola B",
                        date(2026, 1, 2),
                        time(9),
                        time(12),
                    ),
                ]

        view = build_classificacoes_view(
            cast(ft.Page, PageStub()),
            cast(CompetitionRecordsController, CompetitionControllerStub()),
            cast(ProvasController, ProvasControllerStub()),
            {
                "muted": "#727B82",
                "error": "#B42318",
                "text": "#252A2E",
                "surface": "#FFFFFF",
                "table_line": "#DDE2E5",
            },
            lambda content, **kwargs: ft.Container(content=content, **kwargs),
            read_only=True,
        )
        prova_filter, escalao_filter = view.controls[0].controls
        table = view.controls[2].content.controls[2].controls[0]

        self.assertEqual(escalao_filter.value, "Infantis A Femininos")
        self.assertEqual(len(table.rows), 2)
        self.assertEqual(
            [option.text for option in escalao_filter.options],
            ["Infantis A Femininos", "Juvenis"],
        )

        escalao_filter.value = "Juvenis"
        escalao_filter.on_select(None)
        self.assertEqual(len(table.rows), 1)

        prova_filter.value = "2"
        prova_filter.on_select(None)
        self.assertEqual(len(table.rows), 0)


if __name__ == "__main__":
    unittest.main()
