import argparse

from lorenz_modes import run_flask_lorenz_server, run_native_lorenz_pygame


def run_mode_a_flask() -> None:
    """A) Flask mode: Python simulation + browser renderer."""
    run_flask_lorenz_server()


def run_mode_b_native() -> None:
    """B) Native mode: Python simulation + Python rendering (pygame)."""
    run_native_lorenz_pygame()


def main() -> None:
    parser = argparse.ArgumentParser(description="Lorenz attractor runners")
    parser.add_argument(
        "--mode",
        choices=("a", "b"),
        default="a",
        help="a=Flask API + JS renderer, b=native pygame renderer",
    )
    args = parser.parse_args()
    if args.mode == "a":
        run_mode_a_flask()
    else:
        run_mode_b_native()


if __name__ == "__main__":
    main()
