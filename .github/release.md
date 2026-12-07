# How releases work here

1. The scanner is released to PyPI from the private repository. Each version has an entry in CHANGELOG.md, which is
   also https://xbomly.com/changelog/.
2. After a release, the Xbomly Team account refreshes `data/` from that version's rule packs
   (`tools/build-public-repo.py` in the private repository), commits it, and creates a GitHub release here named
   `v<version>` whose notes are that version's changelog entry, word for word.
3. Samples are regenerated when the output format changes.
