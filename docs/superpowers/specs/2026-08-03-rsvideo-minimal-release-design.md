# RSVideo Minimal GitHub Release Design

## Goal

把现有的两个研究代码文件整理成一个最小、可阅读、可运行、可上传 GitHub 的代码包，同时保留现有命令行和模块入口的兼容性。

## Scope

- 拆分 `model/RSVideo.py` 的配置/输出结构、核心模型、证据解析和奖励函数。
- 为 `dataset/RSVideo10K.py` 的记录规范化、加载校验、候选选择、审计和物化逻辑提供按职责分组的轻量导出模块。
- 保留 `model/RSVideo.py` 与 `dataset/RSVideo10K.py` 作为旧入口/兼容层。
- 添加 README、依赖声明、项目元数据、许可证、忽略规则和无数据依赖的测试。
- 不提交视频、JSONL 数据集、模型权重或实验结果；不改变算法语义。

## Proposed Structure

```text
code/
├─ README.md
├─ LICENSE
├─ .gitignore
├─ requirements.txt
├─ pyproject.toml
├─ dataset/
│  ├─ __init__.py
│  ├─ schema.py
│  ├─ loader.py
│  ├─ selection.py
│  ├─ audit.py
│  ├─ materialize.py
│  └─ RSVideo10K.py
├─ model/
│  ├─ __init__.py
│  ├─ config.py
│  ├─ core.py
│  ├─ evidence.py
│  ├─ rewards.py
│  └─ RSVideo.py
└─ tests/
   ├─ test_model.py
   └─ test_dataset.py
```

## Compatibility and Interfaces

- `python model/RSVideo.py` continues to run the existing deterministic smoke test.
- `python dataset/RSVideo10K.py --help` continues to expose the data-release CLI.
- New imports are available from `model` and `dataset` package initializers; dataset submodules are intentionally thin facades to keep the minimal release low-risk.
- Existing public names remain importable from the original two files through explicit re-exports.

## Documentation and Release Policy

README documents installation, smoke-test commands, package layout, data directory expectations, and the fact that large/private data is intentionally excluded. The package uses an MIT license tied to the current release year and keeps generated caches, local data, checkpoints, and build outputs out of version control.

## Validation

- Run the new pure-function tests with `python -m unittest discover -s tests -v`.
- Run the model smoke test with `python model/RSVideo.py` when PyTorch is available.
- Run the dataset CLI help command.
- Compile all Python modules with `python -m compileall -q dataset model tests`.
