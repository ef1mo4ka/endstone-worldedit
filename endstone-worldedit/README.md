[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[project]
name = "endstone-worldedit"
version = "1.0.0"      # Первый релиз
description = "WorldEdit плагин для Endstone"
readme = "README.md"
authors = [{ name = "ef1mo4ka" }]
requires-python = ">=3.13"
dependencies = ["endstone"]

[project.entry-points."endstone"]
worldedit = "endstone_worldedit.main_plugin:WorldEditPlugin"