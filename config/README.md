# Reproducible configuration boundaries

This folder contains reviewed configuration documentation only. It intentionally excludes environment files (including examples), credentials, keys, application state, model files and runtime exports. No executable installer, Compose file or final Project Local implementation is provided. Reviewed disposable experimental source is under `src/candidate-c/`; it does not establish independent reproduction.

See [Candidate A notes](candidate-a/README.md) for the reported versions, image digest, local endpoints, settings and limited synthetic procedure. Reproduction is documented, not yet independently demonstrated by another person. Installation success is not control acceptance.

Future templates must be reviewed, use neutral names such as `settings.example.yaml`, contain placeholders only, and keep actual secrets/state in private ignored locations. Do not copy an existing application's generated configuration wholesale. Use repository-relative fixture paths and operator-chosen absolute runtime paths outside the sharing areas.

Before any candidate run, record exact software/model identity, CPU/RAM/OS, context and reasoning settings, source hash, approved scope/tools, run limits and expected output. Record cold/warm state and deviations. Do not start Candidate C or alter a candidate merely by following documentation here; activation remains a human coordination decision.
