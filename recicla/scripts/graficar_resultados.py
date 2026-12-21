#!/usr/bin/env python3
"""
Genera gráficas de los resultados de entrenamiento de Ultralytics YOLO.

Uso:
    python graficar_resultados.py

Las rutas de los CSV y la carpeta de salida están configuradas en main().

Dependencias:
    pip install pandas matplotlib
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

METRICAS = {
    "metrics/precision(B)": "Precisión",
    "metrics/recall(B)": "Recall",
    "metrics/mAP50(B)": "mAP50",
    "metrics/mAP50-95(B)": "mAP50-95",
}

PERDIDAS = {
    "box_loss": ("train/box_loss", "val/box_loss"),
    "cls_loss": ("train/cls_loss", "val/cls_loss"),
    "dfl_loss": ("train/dfl_loss", "val/dfl_loss"),
}

LEARNING_RATE = ("lr/pg0", "lr/pg1", "lr/pg2")


def cargar_csv(ruta: Path, nombre: str) -> tuple[str, pd.DataFrame]:
    """Carga y valida un CSV de resultados de Ultralytics."""
    if not ruta.is_file():
        raise FileNotFoundError(f"No se encuentra el archivo: {ruta}")

    df = pd.read_csv(ruta)
    df.columns = df.columns.str.strip()

    if "epoch" not in df.columns:
        raise ValueError(f"El archivo {ruta} no contiene la columna 'epoch'.")

    if df.empty:
        raise ValueError(f"El archivo {ruta} está vacío.")

    df = df.sort_values("epoch").reset_index(drop=True)
    return nombre, df


def preparar_grafica(titulo: str, ylabel: str):
    fig, ax = plt.subplots(figsize=(11, 6))
    ax.set_title(titulo, fontsize=14, fontweight="bold")
    ax.set_xlabel("Época")
    ax.set_ylabel(ylabel)
    ax.grid(True, linestyle="--", alpha=0.35)
    return fig, ax


def graficar_metricas(modelos, salida: Path) -> None:
    columnas = [c for c in METRICAS if any(c in df.columns for _, df in modelos)]
    if not columnas:
        print("Aviso: no se encontraron columnas de métricas.")
        return

    fig, axes = plt.subplots(2, 2, figsize=(13, 9))
    fig.suptitle("Comparación de métricas de evaluación", fontsize=15, fontweight="bold")

    for ax, columna in zip(axes.flat, columnas):
        for nombre, df in modelos:
            if columna in df.columns:
                ax.plot(df["epoch"], df[columna], marker="o", markersize=3, label=nombre)

        ax.set_title(METRICAS[columna])
        ax.set_xlabel("Época")
        ax.set_ylabel("Valor")
        ax.set_ylim(bottom=0)
        ax.grid(True, linestyle="--", alpha=0.35)
        ax.legend()

    for ax in axes.flat[len(columnas):]:
        ax.set_visible(False)

    fig.tight_layout()
    fig.savefig(salida / "01_metricas.png", dpi=160, bbox_inches="tight")
    return fig


def graficar_perdidas(modelos, salida: Path) -> None:
    fig, axes = plt.subplots(1, 3, figsize=(16, 5))
    fig.suptitle("Evolución de las pérdidas", fontsize=15, fontweight="bold")

    for ax, (nombre_perdida, columnas) in zip(axes, PERDIDAS.items()):
        for nombre, df in modelos:
            for columna, tipo in zip(columnas, ("Entrenamiento", "Validación")):
                if columna in df.columns:
                    ax.plot(
                        df["epoch"],
                        df[columna],
                        marker="o",
                        markersize=2.5,
                        label=f"{nombre} - {tipo}",
                    )

        ax.set_title(nombre_perdida)
        ax.set_xlabel("Época")
        ax.set_ylabel("Pérdida")
        ax.grid(True, linestyle="--", alpha=0.35)
        ax.legend(fontsize=8)

    fig.tight_layout()
    fig.savefig(salida / "02_perdidas.png", dpi=160, bbox_inches="tight")
    return fig


def graficar_learning_rate(modelos, salida: Path) -> None:
    columnas_disponibles = [
        c for c in LEARNING_RATE
        if any(c in df.columns for _, df in modelos)
    ]
    if not columnas_disponibles:
        print("Aviso: no se encontraron columnas de learning rate.")
        return

    fig, ax = preparar_grafica("Evolución del learning rate", "Learning rate")

    for nombre, df in modelos:
        for columna in columnas_disponibles:
            if columna in df.columns:
                ax.plot(df["epoch"], df[columna], label=f"{nombre} - {columna}")

    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(salida / "03_learning_rate.png", dpi=160, bbox_inches="tight")
    return fig


def mostrar_resumen(modelos) -> None:
    print("\nRESUMEN DE LOS ENTRENAMIENTOS")
    print("-" * 72)

    for nombre, df in modelos:
        print(f"\n{nombre}")
        print(f"Épocas registradas: {len(df)}")
        print(f"Última época registrada: {df['epoch'].iloc[-1]}")

        for columna, etiqueta in METRICAS.items():
            if columna in df.columns:
                mejor_indice = df[columna].idxmax()
                mejor = df.loc[mejor_indice]
                print(
                    f"{etiqueta:12}: mejor {mejor[columna]:.4f} "
                    f"(época {int(mejor['epoch'])}) | "
                    f"último {df[columna].iloc[-1]:.4f}"
                )


def main() -> None:
    # Rutas configuradas respecto a la ubicación de este script.
    # El script está en: proyecto/scripts/graficar_resultados.py
    RAIZ_PROYECTO = Path(__file__).resolve().parent.parent

    CSV_GARBAGE = (
        RAIZ_PROYECTO
        / "runs" / "recicla" / "garbage_detection_prueba" / "results.csv"
    )
    CSV_TACO = (
        RAIZ_PROYECTO
        / "runs" / "recicla" / "taco_5_clases-4" / "results.csv"
    )
    CARPETA_SALIDA = RAIZ_PROYECTO / "runs" / "recicla" / "comparativa_graficas"

    try:
        modelos = [
            cargar_csv(CSV_GARBAGE, "Garbage Detection"),
            cargar_csv(CSV_TACO, "TACO"),
        ]

        CARPETA_SALIDA.mkdir(parents=True, exist_ok=True)

        # Crear y guardar las gráficas, manteniendo las ventanas abiertas.
        graficar_metricas(modelos, CARPETA_SALIDA)
        graficar_perdidas(modelos, CARPETA_SALIDA)
        graficar_learning_rate(modelos, CARPETA_SALIDA)
        mostrar_resumen(modelos)

        print(f"\nGráficas guardadas en: {CARPETA_SALIDA}")
        print("Cierra las ventanas de las gráficas para finalizar el programa.")
        plt.show()

    except (FileNotFoundError, ValueError, pd.errors.ParserError) as error:
        raise SystemExit(f"\nError: {error}") from error


if __name__ == "__main__":
    main()
