# Paper selection

Checked 2026-12-02. Speed-first selection: two candidates shortlisted, the first one that passes the feasibility gate is taken. The gate asks for verified authorship, an open full text, pip-installable code or a reimplementation path, public data with known terms, a primary experiment that fits a CPU-only Apple laptop in about 15 minutes per run (30 minutes with its clean rerun), and a scale at which the reported effect should still show.

Her journal and conference papers listed on OpenAlex are not open access, so both candidates are her open Concordia theses. Each names the journal version of its chapter. Those journal versions were not read, and whether they report the same numbers is unverified.

## Candidate 1: Langevin mixture classifier against SVM kernels for Enron email foldering

- Title: Statistical Analysis of Spherical Data: Clustering, Feature Selection and Applications (Ph.D. thesis), Chapter 2, "Hybrids of Generative Discriminative Models for Spherical Data", Section 2.4.2 "Email Categorization", Table 2.5.
- Venue and year: Concordia University, Department of Electrical and Computer Engineering, May 2014. The chapter's journal version is O. Amayri and N. Bouguila, "Beyond hybrid generative discriminative learning: spherical data classification", Pattern Analysis and Applications, 2013 (https://doi.org/10.1007/s10044-013-0323-0, not open access).
- Authors and her position: sole author of the thesis. Journal version: first author, with Nizar Bouguila; OpenAlex lists both at Concordia University.
- Open-access URL: https://spectrum.library.concordia.ca/978684/1/Amayri_PhD_F2014.pdf (161 PDF pages).
- Code: none released; the thesis gives no code link. The method is reimplementable from the text: EM for a finite Langevin (von Mises-Fisher) mixture with spherical k-means initialization (Algorithm 1) and MML model selection (Eqs. 2 to 15, Algorithm 2). Plan: numpy, scipy and scikit-learn from pip.
- Data: Enron Email Dataset, CMU distribution (https://www.cs.cmu.edu/~enron/), May 7, 2015 version, one tarball of 443,254,787 bytes (HTTP Content-Length, 2026-12-02). Terms: no formal license; the page says the data was made public by the Federal Energy Regulatory Commission, is distributed "as a resource for researchers", and asks users to respect the privacy of the people involved. The tarball goes to the shared cache, and no message text goes into any public file. The thesis cites the same page, but the version it used is not stated. Older versions are no longer distributed, so per-user counts may differ from its Table 2.4.
- Feasibility gate:
  - Authorship: pass (title page, OpenAlex).
  - Access: pass (open PDF, sha256 recorded in SOURCES.md).
  - Artifact: pass by reimplementation (no released code).
  - Data: pass with conditions (public download, research-use note, privacy request).
  - Compute fit: pass by estimate, not yet run. One user has 1,188 to 4,477 emails (Table 2.4). Langevin EM on sparse L2-normalized count vectors costs a few sparse matrix products per iteration, and the SVM baselines on a few thousand documents take seconds to minutes in scikit-learn.
  - Scale: pass. Table 2.5 reports each Enron user separately, so two or three users (for example sanders-r with 1,188 emails and lokay-m with 2,489) keep the comparison it reports.
- Substance (100): scientific value 18 of 30, centrality 22 of 25, headroom 15 of 20, scale invariance 10 of 15, application and fit 8 of 10, total 73.
  - Scientific value: a generative mixture classifier beating three SVM kernels on email foldering. The reported gaps are uneven: LMM minus the best SVM is 0.09 points on kaminski-v but 34.09 points on williams-w3.
  - Centrality: Langevin mixtures are the subject of the whole thesis, and 8 of the 15 works OpenAlex lists for her concern spherical data or Langevin mixtures.
  - Headroom: the thesis leaves the Table 2.5 classifier construction, the GMM setup and the evaluation protocol open (Section 2.4 states stratified 10-fold cross-validation; Section 2.4.2 describes chronological incremental splits).
  - Scale invariance: results are per user, but the dataset version may differ.
  - Fit: mixture models and kernel classification on public text are her listed specializations.

## Candidate 2: SVM kernels and feature mappings for spam filtering on trec05p-1

- Title: On Email Spam Filtering Using Support Vector Machine (master's thesis), Chapter 2, Section 2.3 "Experimental Results", Tables 2.3 to 2.14 and Figure 2.1.
- Venue and year: Concordia Institute for Information Systems Engineering, Concordia University, 2009. The chapter's journal version is O. Amayri and N. Bouguila, "A study of spam filtering using support vector machines", Artificial Intelligence Review, 2010 (https://doi.org/10.1007/s10462-010-9166-x, not open access).
- Authors and her position: sole author of the thesis. Journal version: first author, with Nizar Bouguila; OpenAlex lists both at Concordia University.
- Open-access URL: https://spectrum.library.concordia.ca/976212/1/MR63317.pdf (65 PDF pages).
- Code: none released. The thesis cites SVMlight (http://svmlight.joachims.org/). Distance-based kernels are reimplementable in scikit-learn; the string kernels are not available as a pip package.
- Data: TREC 2005 Public Spam Corpus trec05p-1 (92,189 messages), linked from https://trec.nist.gov/data/spam.html. Its README (https://trec.nist.gov/data/spam/trec05p-1.tgz.README.txt) says "Permission is granted for research use by registered participants in TREC 2005" and "Permission is NOT granted to publish this corpus or any material portion (including file names and judgements)".
- Feasibility gate:
  - Authorship: pass.
  - Access: pass.
  - Artifact: partial (no code; string kernels need a custom implementation).
  - Data: fail. The stated permission covers registered TREC 2005 participants only, and this project is not one.
  - Compute fit: partial. Section 2.3 trains on the first 50,000 emails; the string-kernel runs would not fit 15 minutes on a CPU.
  - Scale: pass for the distance-based kernels on a subset.
- Substance (100): scientific value 15 of 30, centrality 15 of 25, headroom 12 of 20, scale invariance 10 of 15, application and fit 8 of 10, total 60. The 2010 journal version is her most cited work on OpenAlex (122 citations). But only 5 of her 15 listed works are on SVM spam filtering, against 8 of 15 on spherical models, and the data permission fails.

## Chosen paper

Chosen paper: Candidate 1, Statistical Analysis of Spherical Data: Clustering, Feature Selection and Applications (O. Amayri, Ph.D. thesis, Concordia University, 2014), Chapter 2, Section 2.4.2 and Table 2.5: Langevin mixture model classification against GMM and SVM (polynomial, RBF, sigmoid) on Enron email folders.

Why it won: it passed the gate first, and its data terms are usable where Candidate 2's are not. It also sits at the center of her thesis work, and the per-user design lets a two or three user subset keep the comparison it reports. No candidates beyond these two were examined.
