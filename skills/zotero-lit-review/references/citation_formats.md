# 引用格式对照表

> ⚠️ **通用模板说明**：本文档为领域通用版，所有引用示例均为占位符。使用时请替换为你的研究领域对应的实际参考文献。

## 常用引用格式快速参考

### GB/T 7714-2015（顺序编码制）—— 默认格式

**适用场景**：中国学位论文、国家自然科学基金、中文期刊

#### 文内引用标注
- 单篇：（李明等，2023）
- 两篇：（王华，2021；张伟，2022）
- 三篇及以上：（陈军等，2020）

#### 文末参考文献格式

**期刊文章**：
```
[1] 作者1, 作者2, 作者3, 等. 文章标题[J]. 期刊名称, 年份, 卷(期): 起止页码.
```
示例：
```
[1] Smith J, Johnson A, Williams B, et al. Enhanced thermal conductivity in microchannel heat sinks with nanofluids[J]. International Journal of Heat and Mass Transfer, 2023, 198: 123-135.
```

**中文期刊文章**：
```
[2] 张伟, 李娜, 王强. 集成电路封装热阻优化研究[J]. 电子学报, 2023, 51(5): 1120-1128.
```

**书籍章节**：
```
[3] Incropera F P, DeWitt D P, Bergman T L, et al. Fundamentals of heat and mass transfer[M]//Introduction to Heat Transfer. 7th ed. Hoboken: Wiley, 2021: 1-50.
```

**学位论文**：
```
[4] 陈军. 先进封装散热结构设计与优化研究[D]. 上海: 上海交通大学, 2023.
```

**会议论文**：
```
[5] Li H, Wang Y. Thermal management of 3D IC with through-silicon-via cooling[C]//IEEE 72nd Electronic Components and Technology Conference. San Diego, 2022: 1-6.
```

---

### APA 7th Edition

**适用场景**：国际期刊（SCI/SSCI）、英文综述、美国/欧洲学位论文

#### 文内引用标注
- 单篇：`(Smith et al., 2023)`
- 两篇：`(Smith et al., 2023; Johnson et al., 2022)`
- 直接引用带页码：`(Smith et al., 2023, p. 125)`

#### 文末参考文献格式

**期刊文章（作者≥3人时只列前19人+...）**：
```
Author, A. A., Author, B. B., & Author, C. C. (Year). Title of article. Title of Periodical, volume(issue), page–page. https://doi.org/xxxxx
```
示例：
```
Smith, J., Johnson, A., Williams, B., Chen, L., & Wang, Y. (2023). Enhanced thermal conductivity in microchannel heat sinks with nanofluids. International Journal of Heat and Mass Transfer, 198, 123-135. https://doi.org/10.1016/j.ijheatmasstransfer.2023.123456
```

**中文文献（APA格式）**：
```
Zhang, W., Li, N., & Wang, Q. (2023). 集成电路封装热阻优化研究. 电子学报, 51(5), 1120-1128.
```
> ⚠️ 注意：APA格式中，中文文献的作者姓名格式与中文原格式一致，无需拼音化。

**书籍**：
```
Incropera, F. P., DeWitt, D. P., Bergman, T. L., & Lavine, A. S. (2021). Fundamentals of heat and mass transfer (7th ed.). Wiley.
```

**会议论文**：
```
Li, H., & Wang, Y. (2022). Thermal management of 3D IC with through-silicon-via cooling. In IEEE 72nd Electronic Components and Technology Conference (pp. 1-6). IEEE.
```

---

### IEEE 格式

**适用场景**：IEEE 期刊和会议、电子工程/计算机领域

#### 文内引用标注
- 顺序编号方括号：`[1]`、`[2]`
- 多篇：`[1]–[3]`、`[1], [4], [6]`

#### 文末参考文献格式

**期刊文章**：
```
[1] J. Smith, A. Johnson, and B. Williams, "Enhanced thermal conductivity in microchannel heat sinks with nanofluids," Int. J. Heat Mass Transf., vol. 198, pp. 123–135, 2023.
```

**中文文献**：
```
[2] W. Zhang, N. Li, and Q. Wang, "集成电路封装热阻优化研究," 电子学报, vol. 51, no. 5, pp. 1120–1128, 2023.
```

**会议论文**：
```
[3] H. Li and Y. Wang, "Thermal management of 3D IC with through-silicon-via cooling," in IEEE 72nd ECTC, San Diego, 2022, pp. 1–6.
```

---

## 常见错误避免

| 错误类型 | 错误示例 | 正确做法 |
|----------|----------|----------|
| 作者姓名顺序颠倒 | (B. Smith) | (Smith B) |
| 年份错误 | (Smith, 2022) | (Smith, 2023) |
| DOI 缺失 | Int J Heat Mass Transf, 2023, 198:123 | Int J Heat Mass Transf. 2023;198:123-135 |
| 标点错误 | Int J Heat Mass Transf 2023; 198: 123-135 | Int J Heat Mass Transf. 2023;198:123-135 |
| 页码缺失 | J. Electron. Packag. 2021;143:041001 | J. Electron. Packag. 2021;143(4):041001-8 |
| 期刊名缩写错误 | Int. J. Heat Mass Transfer | Int. J. Heat Mass Transf. |

---

## Zotero 导出引用格式

在 Zotero 中可快速导出指定格式的引用：

1. 选中需要导出的文献条目
2. 右键 → "Create Bibliography from Item(s)"
3. 选择 Output Format（GB/T 7714-2015 或 APA）
4. 复制粘贴到文档

或在 Zotero 中使用 Better BibTeX 插件：
```bibtex
@article{smith2023thermal,
  author = {Smith, J. and Johnson, A. and Williams, B.},
  title = {Enhanced thermal conductivity in microchannel heat sinks with nanofluids},
  journal = {International Journal of Heat and Mass Transfer},
  year = {2023},
  volume = {198},
  pages = {123--135},
  doi = {10.1016/j.ijheatmasstransfer.2023.123456}
}
```
