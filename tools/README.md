# Local tools

Utilities used on a developer machine. Large or redistributable binaries stay out of git (see `.gitignore`).

| Path | Purpose |
|------|---------|
| `7zip/7zr.exe` | Unpack HuggingFace MassHumanBurns archives (`datasets/extract_masshumanburns.py`) |
| `plantuml.jar` | Export Appendix E / architecture PNGs from `.puml` sources |
| `_srs_diagrams/` | Exported SRS and architecture figures (committed) |

## PlantUML JAR

Download once into this folder:

```powershell
Invoke-WebRequest -Uri "https://github.com/plantuml/plantuml/releases/download/v1.2024.8/plantuml-1.2024.8.jar" -OutFile "tools/plantuml.jar"
```

Regenerate figures:

```powershell
java -jar tools/plantuml.jar -tpng Documenations/Architectural_Diagram_plantuml.puml -o ../../tools/_srs_diagrams
java -jar tools/plantuml.jar -tpng Documenations/SRS/Appendix_E_plantuml_usecase.puml -o ../../tools/_srs_diagrams
```

Or paste `.puml` files at [plantuml.com](https://www.plantuml.com/plantuml/uml/) and save PNGs under `_srs_diagrams/`.