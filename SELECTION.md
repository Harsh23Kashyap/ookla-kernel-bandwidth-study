# Paper selection: Ellen Zegura

Checked: 2026-12-01. Speed-first rule (Harsh, 1 Dec): at most 2 candidates, take the first that passes the feasibility gate. No pre-screen file existed at tracker/eligibility/ellen-zegura-georgia-tech.json, so nothing was inherited. Candidates came from the OpenAlex works list for author A5046123988 (2021 onward, 41 works) filtered to quantitative networking papers with an open-access PDF.

## Candidate 1: Mobile Internet Quality Estimation using Self-Tuning Kernel Regression

- Venue and year: arXiv preprint 2311.05641v1, November 2023 (ICML template; no journal reference on arXiv)
- Authors: Hanyang Jiang, Henry Shaowu Yuchi, Yao Xie (H. Milton Stewart School of Industrial and Systems Engineering, Georgia Tech); Elizabeth Belding (Department of Computer Science, UC Santa Barbara); Ellen Zegura (School of Computer Science, Georgia Tech). Zegura is 4th of 5 authors. Corresponding author: Yao Xie. Verified from the affiliation block of the arXiv source main.tex.
- Open-access URL: https://arxiv.org/abs/2311.05641
- Code: no code URL in the paper or the arXiv source bundle (searched main.tex for links and "github"). No license applies; the method is about 3 equations and would be reimplemented from the paper with numpy and scikit-learn.
- Data: Speedtest by Ookla Global Fixed and Mobile Network Performance Map Tiles, public at s3://ookla-open-data (anonymous HTTPS works, HTTP 200 checked on a 2022 Q1 mobile parquet). License: CC BY-NC-SA 4.0, stated in the README of https://github.com/teamookla/ookla-open-data and on the AWS registry page. The repo has no LICENSE file (HTTP 404). Noncommercial research use with attribution fits this package.
- Network measurement rule: published dataset only, no live probing. Met.

Feasibility gate:
- Authorship: pass (Zegura is a co-author with Georgia Tech SCS affiliation).
- Access: pass (arXiv PDF and source bundle downloaded).
- Artifact: partial (no released code; reimplementation needed, which is small).
- Data: pass with a caveat (public and licensed; the exact quarter, state clipping and "score" formula are not given, so the dataset must be rebuilt by documented choices).
- Compute fit: pass (k-nearest-neighbor kernel regression on about 28,587 Georgia tiles and 7,579 New Mexico tiles; a GP on a 10% subsample; minutes on a CPU laptop with pip packages).
- Scale: pass (the paper's full scale fits; no downscaling needed).
- Result: PASS.

Substance scores:
- Scientific value 18/30: a simple adaptive-bandwidth idea; the claimed gain is in MSE and max error, not MAE.
- Centrality 15/25: Zegura's broadband-equity measurement line; she is not first or last author.
- Headroom 16/20: no code, unspecified data window, no repeated splits or error bars, so a careful reproduction with seeds and confidence intervals adds real information.
- Scale invariance 14/15: runs at full paper scale.
- Application and fit 8/10: connects to BEAD served/underserved classification that the paper also tests.
- Total: 71/100.

## Candidate 2: A Tale of Three Datasets: Towards Characterizing Mobile Broadband Access in the United States

- Venue and year: Communications of the ACM, 2022 (DOI 10.1145/3462672); arXiv 2102.07288v1
- Authors: Tarun Mangla, Esther Showalter, Vivek Adarsh, Kipp Jones, Morgan Vigil-Hayes, Elizabeth Belding, Ellen Zegura (last author). Affiliations not checked because the gate failed first.
- Data: FCC Form 477 coverage shapefiles (public), a Skyhook crowdsourced dataset (the arXiv source describes Skyhook as a commercial location service whose subscribed apps report network information; no public release found), and the authors' own May 2019 drive measurements in northern New Mexico (no release found).
- Feasibility gate: data FAIL (the central comparison needs the Skyhook data). Not scored.

## Chosen paper

Winner: Candidate 1, "Mobile Internet Quality Estimation using Self-Tuning Kernel Regression" (arXiv 2311.05641v1). It is the first candidate that passed the gate: public licensed data, CPU-only, primary experiment (Tables 3 to 8 error comparison) expected well under 30 minutes. The cost is that no code was released, so the baseline is a separately implemented reimplementation and fidelity is judged against the reported tables with a stated tolerance.
