"""Temporary check: does Container(animate=...) animate width in Flet 1.1.2?"""

import asyncio

import flet as ft


def main(page: ft.Page) -> None:
    page.padding = 0
    page.window.width = 500
    page.window.height = 300

    box = ft.Container(
        width=260,
        bgcolor="#536B7B",
        animate=ft.Animation(600, ft.AnimationCurve.EASE_OUT),
    )
    page.add(
        ft.Row(
            [
                box,
                ft.Container(expand=True, bgcolor="#F7F8F9"),
            ],
            spacing=0,
            expand=True,
        )
    )

    async def capture() -> None:
        await asyncio.sleep(1.0)
        page.enable_screenshots = True
        page.update()
        with open("temp_before.png", "wb") as file:
            file.write(await page.take_screenshot())

        box.width = 84
        page.update()
        await asyncio.sleep(0.18)
        with open("temp_mid.png", "wb") as file:
            file.write(await page.take_screenshot())

        await asyncio.sleep(0.8)
        with open("temp_after.png", "wb") as file:
            file.write(await page.take_screenshot())
        await page.window.close()

    page.run_task(capture)


ft.run(main)
