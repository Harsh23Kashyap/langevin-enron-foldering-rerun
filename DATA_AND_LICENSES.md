# Data and licenses

## Data used

- Enron Email Dataset, CMU distribution (https://www.cs.cmu.edu/~enron/), release of May 7, 2015: enron_mail_20150507.tar.gz, 443,254,787 bytes, sha256 b3da1b3fe0369ec3140bb4fbce94702c33b7da810ec15d718b3fadf5cd748ca7.
  - Terms: no formal license. The page says the data was made public by the Federal Energy Regulatory Commission, is distributed "as a resource for researchers", and asks users "to be sensitive to the privacy of the people involved".
  - Not redistributed. The tarball and the seven-user extract (decompressed content sha256 d7ec05b4ae9d3fb982030a86699588685c2650fea7acdc882dd4a9bc02cfc03d) stay in a shared cache outside this package. environment/README.md gives the download and extraction commands.
  - What this package keeps from it: per-email predictions as integer folder ids, round numbers and email positions, per-round accuracies and counts. No subject, body, address or other message text is in any file here. The user names (beck-s, lokay-m, williams-w3, farmer-d, sanders-r) are the public folder names of the CMU release.

## Paper

- O. Amayri, "Statistical Analysis of Spherical Data: Clustering, Feature Selection and Applications", Ph.D. thesis, Concordia University, 2014: https://spectrum.library.concordia.ca/978684/1/Amayri_PhD_F2014.pdf. The title page reads "© Ola Amayri, 2014" and states no open license. Read only; the PDF is not redistributed. Numbers quoted from Table 2.4 and Table 2.5 are cited to it.

## Metadata

- OpenAlex (https://api.openalex.org), released under CC0: used for the author's work list and affiliations.

## Our code and text

- MIT (LICENSE), for everything in src/, scripts/, tests/, validate/, website/ (excluding node_modules) and the documents in this folder.
- Dependencies keep their own licenses (THIRD_PARTY_NOTICES.md). All are permissive (BSD, MIT, Apache 2.0), so MIT for our code needs no change.

## Not used

- TREC 2005 Public Spam Corpus: screened and rejected, because its README limits permission to registered TREC 2005 participants (https://trec.nist.gov/data/spam/trec05p-1.tgz.README.txt). Not downloaded.
