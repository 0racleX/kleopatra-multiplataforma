"""Aplica los cambios de macOS sobre el código de Kleopatra.

Uso: python -m macos.apply_changes <árbol de kleopatra>
Inserta por anclas y falla si alguna no aparece exactamente una vez.
"""
import shutil
import sys
from pathlib import Path

PATCHES = Path(__file__).resolve().parent.parent / "patches" / "macos"

SUBDIRECTORY = """if (APPLE)
    add_subdirectory(macos)
endif()
"""

BUNDLE_PROPERTIES = """if (APPLE)
    set_target_properties(kleopatra_bin PROPERTIES
        MACOSX_BUNDLE_BUNDLE_NAME "Kleopatra"
        MACOSX_BUNDLE_GUI_IDENTIFIER "org.kde.kleopatra"
        MACOSX_BUNDLE_SHORT_VERSION_STRING "${kleopatra_version}"
        MACOSX_BUNDLE_BUNDLE_VERSION "${kleopatra_version}"
        MACOSX_BUNDLE_LONG_VERSION_STRING "Kleopatra ${KLEOPATRA_VERSION_STRING}"
    )
endif()
"""

CALL = """
#ifdef Q_OS_MACOS
    // must be done before GpgME looks up gpgconf
    useBundledGnuPG();
#endif
"""


def _insert(text: str, anchor: str, addition: str, *, before: bool = False) -> str:
    found = text.count(anchor)
    if found != 1:
        raise ValueError(f"El ancla {anchor!r} aparece {found} veces")
    return text.replace(anchor, addition + anchor if before else anchor + addition)


def apply(tree: Path) -> None:
    source = Path(tree) / "src"
    if (source / "macos").exists():
        raise ValueError("Los cambios ya están aplicados")
    cmake_path, main_path = source / "CMakeLists.txt", source / "main.cpp"
    cmake = cmake_path.read_text(encoding="utf-8")
    main = main_path.read_text(encoding="utf-8")
    function = (PATCHES / "use_bundled_gnupg.cpp").read_text(encoding="utf-8")

    # todas las anclas se comprueban antes de escribir
    cmake = _insert(cmake, "add_subdirectory(conf)\n", SUBDIRECTORY)
    cmake = _insert(cmake, "set_target_properties(kleopatra_bin PROPERTIES OUTPUT_NAME kleopatra)\n", BUNDLE_PROPERTIES)
    main = _insert(main, "int main(int argc, char **argv)\n", function, before=True)
    main = _insert(main, "    startupTimer.start();\n", CALL)

    shutil.copytree(PATCHES / "files", source / "macos")
    cmake_path.write_text(cmake, encoding="utf-8", newline="\n")
    main_path.write_text(main, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__, file=sys.stderr)
        sys.exit(2)
    apply(Path(sys.argv[1]))
