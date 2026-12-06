# MA-EffUNet

Code accompanying the manuscript **"MA-EffUNet: an attention-augmented EfficientNet-B1 U-Net for optic disc and cup segmentation and cup-to-disc ratio measurement, with a controlled ablation and cross-dataset evaluation"** (submitted to *Clinical eHealth*, revision 2026).

The repository contains the complete analysis notebook, the split manifests, the protocol lock files and the per-image result files used for every table in the manuscript. Fundus images and trained checkpoints are **not** redistributed.

> **Intended use.** Research code for optic disc (OD) and optic cup (OC) segmentation and vertical cup-to-disc ratio (VCDR) measurement. It is not a medical device and was not evaluated for clinical diagnosis.

## Contents

| Path | Description |
|---|---|
| `REVISI CEH 24112026.ipynb` | Full pipeline: data audit, manifests and splits, model definitions, training, evaluation, statistics, ROI and comparator experiments |
| `manifests/` | Split manifests (sample identifiers and source dataset only; no local paths) |
| `locks/` | Protocol lock files written before the test sets were opened |
| `results/` | Per-image result files and summary tables (pooled, cross-dataset, ROI and comparator sessions) |
| `CHECKSUMS.sha256` | SHA-256 checksums of all files in `manifests/`, `locks/` and `results/` |
| `requirements.txt` | Python dependencies |
| `export_for_github.py` | Helper used to copy manifests, locks and results from the local output folders, remove local paths and write the checksums |

## Data

Images and masks are taken from the **Standardized Multi-Channel Dataset for Glaucoma (SMDG-19)** on Kaggle:
<https://www.kaggle.com/datasets/deathtrooper/multichannel-glaucoma-benchmark-dataset> (DOI: 10.34740/KAGGLE/DS/2329670).

Only two of its datasets are used:

| Dataset | Images | Glaucomatous |
|---|---|---|
| ORIGA-light | 650 | 168 |
| DRISHTI-GS1 (train + test) | 101 | 70 |

SMDG standardizes each photograph and its masks (background cropped, fundus centred, padded and resized to 512 x 512 pixels). Please follow the terms stated on the Kaggle page and those of the original datasets, and cite the original dataset papers.

After downloading, the folder is expected to look like this:

```
<DATASET_DIR>/
  metadata_standardized.csv
  fundus/
  optic-disc/
  optic-cup/
```

## Environment

Experiments were run with Python 3.11.9, PyTorch 2.5.1 (CUDA 12.1) and torchvision on Windows with an NVIDIA GeForce GTX 1650 (4 GB).

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate    Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
```

The encoder uses the ImageNet weights of `torchvision.models.efficientnet_b1`, which are downloaded automatically on first use.

## How to run

1. Open `REVISI CEH 24112026.ipynb` in Jupyter.
2. In **Block A**, set `DATASET_DIR` to the SMDG folder and set the output folders (in the notebook these are local paths such as `C:\...` and `D:\...`; replace them with your own).
3. Run the blocks in order:

| Notebook part | Purpose |
|---|---|
| Blocks A-C | Data audit, mask diagnostics, image/mask pairing |
| Blocks D1-D3 | Master manifest, splits (seed 42, stratified by source dataset) and freezing of the active manifest |
| Blocks E-G | Eight model configurations, dataset/DataLoader, training and validation engine |
| Blocks H-I, J1-J3 | Smoke test, full training runner, disk checks and resumable training |
| Following cells | Pooled test evaluation, paired statistics (Wilcoxon, bootstrap CI, Holm), CDR agreement (ICC, Bland-Altman), AUC, computational cost, TTA and post-processing ablation, cross-dataset experiments |
| "SKENARIO BARU DENGAN ROI" | Optic-disc ROI sensitivity analysis (oracle and displaced crops) |
| "Sel A-C" (comparators) | Plain U-Net and Attention U-Net trained under the same protocol |

Long runs (8 configurations x 5 seeds per protocol) were executed with the resumable runner; completed runs are skipped automatically.

## Main settings

| Setting | Value |
|---|---|
| Input size | 384 x 384 (from 512 x 512) |
| Encoder | EfficientNet-B1, ImageNet weights |
| Optimizer | AdamW, learning rate 1e-4, weight decay 1e-4 |
| Batch size | 4 |
| Loss | BCE + weighted Dice, lambda_OD = 1.0, lambda_OC = 1.8 |
| Epochs | up to 120, early stopping (patience 15); DRISHTI-GS to ORIGA step-matched (800 epochs, patience 100) |
| Seeds | 42, 123, 777, 2024, 3407 |
| Thresholds | 0.5 (OD) and 0.5 (OC) |
| Test-time augmentation | horizontal flip, logits averaged before sigmoid |

Full details are given in Table 2 and Supplementary Table S1 of the manuscript.

## Reproducing the tables

All numbers in the manuscript are computed from the per-image files in `results/`. Verify file integrity with:

```bash
sha256sum -c CHECKSUMS.sha256
```

## Citation

If you use this code, please cite the manuscript (citation details will be added after publication) and the SMDG, ORIGA-light and Drishti-GS papers.

## License

The code is released under the MIT License (see `LICENSE`). The license does not cover the SMDG, ORIGA-light or Drishti-GS data.
