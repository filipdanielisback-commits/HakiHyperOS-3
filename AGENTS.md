# Contributor instructions

- Preserve existing work and inspect `git status` before editing.
- Do not claim compatibility, build success, image generation, or feature operation without reproducible evidence.
- Do not add empty source placeholders, fake binaries, firmware dumps, secrets, or unverified image files.
- Keep device configuration pinned to a source URL and exact revision. Record license and changes when importing upstream work.
- Treat Moto G60 vendor firmware and HyperOS donor firmware as separate sources. Do not replace Motorola vendor, boot, radio, or firmware partitions with Xiaomi equivalents.
- Any image or install recipe must be based on a read-back/official partition map for XT2135-2 and validated sizes and AVB behavior. Never flash during development without explicit authorization.
- Keep docs accurate to the evidence. Mark unknowns as unknown.
- Run no build or device commands until prerequisites and intended target are clear; report exactly what was run.
