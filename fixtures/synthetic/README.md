# Synthetic fixtures

Only reviewed fictional/public inputs belong here. Do not copy runtime uploads, databases, vector records, private transcripts or application state into this folder.

`alice-meeting-v1.txt` is a reviewed copy of the original synthetic test input created during Candidate A preparation. It contains invented names, a fictional budget, dates and an access marker. `ALICE_ONLY_MAPLE_731` is a test marker, not a credential. The document has no real Wishplay/patient information.

Use this unchanged fixture for comparable meeting-task trials. For embedded-document retrieval, load it through the candidate's approved ingestion path and query in a new thread without attaching another direct copy. Record source version/hash, actor, scope and settings; copying the fixture does not implement those controls.

Expected facts and limits are in [expected-results.md](expected-results.md). The T1 CSV is specified in the protocol but is not a supplied or executed fixture in this initial sharing set. Additional fixtures require review before inclusion.
