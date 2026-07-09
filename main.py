import datetime
import requests
import flet as ft


def main(page: ft.Page):
    page.title = "MLB Jornada"
    page.padding = 20

    ano_actual = datetime.date.today().year

    texto_estado = ft.Text(
        "Presiona el botón para cargar los partidos", size=16, color="grey"
    )
    lista_juegos = ft.Column(spacing=10, scroll=ft.ScrollMode.AUTO)

    def obtener_datos_mlb(fecha_str):
        url = f"https://statsapi.mlb.com/api/v1/schedule?sportId=1&date={fecha_str}"
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        return response.json()

    def cargar_jornada(e):
        btn_cargar.disabled = True
        texto_estado.value = "Conectando con la API de la MLB..."
        texto_estado.color = "blue"
        lista_juegos.controls.clear()
        page.update()

        fecha_hoy = datetime.date.today().strftime("%Y-%m-%d")

        try:
            data = obtener_datos_mlb(fecha_hoy)
            juegos = []
            fecha_mostrada = fecha_hoy

            if "dates" in data and len(data["dates"]) > 0:
                juegos = data["dates"][0]["games"]
            else:
                fecha_respaldo = "2026-04-02"
                data = obtener_datos_mlb(fecha_respaldo)
                if "dates" in data and len(data["dates"]) > 0:
                    juegos = data["dates"][0]["games"]
                    fecha_mostrada = f"{fecha_respaldo} (Muestra)"

            if juegos:
                texto_estado.value = f"Partidos obtenidos para: {fecha_mostrada}"
                texto_estado.color = "green"

                for juego in juegos:
                    estado = juego.get("status", {}).get(
                        "detailedState", "Programado"
                    )
                    vis = juego.get("teams", {}).get("away", {})
                    loc = juego.get("teams", {}).get("home", {})

                    equipo_vis = vis.get("team", {}).get("name", "Visitante")
                    carreras_vis = vis.get("score", 0)
                    equipo_loc = loc.get("team", {}).get("name", "Local")
                    carreras_loc = loc.get("score", 0)

                    texto_partido = f"[{estado}] {equipo_vis} ({carreras_vis}) vs {equipo_loc} ({carreras_loc})"

                    lista_juegos.controls.append(
                        ft.Container(
                            content=ft.Text(
                                texto_partido, size=14, color="black"
                            ),
                            padding=12,
                            bgcolor="#e1e1e1",
                            border_radius=8,
                        )
                    )
            else:
                texto_estado.value = "No se encontraron partidos disponibles."
                texto_estado.color = "orange"

        except Exception as ex:
            texto_estado.value = f"Error de conexión: {ex}"
            texto_estado.color = "red"

        btn_cargar.disabled = False
        page.update()

    btn_cargar = ft.FilledButton(
        content=ft.Text("ACTUALIZAR JORNADA", weight=ft.FontWeight.BOLD),
        on_click=cargar_jornada,
    )

    page.add(
        ft.Text(
            f"Temporada MLB {ano_actual}",
            style=ft.TextThemeStyle.HEADLINE_SMALL,
        ),
        ft.Divider(),
        btn_cargar,
        ft.Container(height=10),
        texto_estado,
        ft.Container(height=10),
        lista_juegos,
    )


if __name__ == "__main__":
    ft.app(target=main)