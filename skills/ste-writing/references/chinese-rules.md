# Chinese controlled writing

ASD-STE100 defines English only. Its dictionary, spelling, parts of speech and
punctuation are English. What transfers to Chinese is the syntax constraint.
Chinese academic writing fails in different ways: long modifiers, shell verbs,
empty evaluation, connector skeletons and misplaced 被 sentences.

This page maps the STE rules onto Chinese and gives a mechanical diagnostic for
each. The thresholds are estimates, not standard values.

## 1. Rule mapping

| STE rule | Chinese practice | Mechanical check |
|---|---|---|
| 4.1 / 6.1 One idea per sentence | One claim per sentence. Start a new sentence for the second claim. | Count the commas. Flag more than four clauses. |
| 5.1 / 6.3 Sentence length | 40 characters for a step, 55 for an explanation (estimates). | Count the CJK characters. |
| 3.6 Active voice | Actor first. Avoid 被. Do not use 得到／受到／获得 with a verb. | Match 被… and 得到… |
| 3.7 Verb, not nominalization | Delete 进行／加以／予以／给予 with a noun. | Match shell verbs. |
| 2.1 Multi-word nouns | No more than two 的 in one noun phrase. Split a modifier longer than 15 characters. | Count 的. |
| 1.11 / 9.4 One term per concept | On first use write 中文名（English）. Then use one form. | Manual check. |
| 8.1 Punctuation | Full-width marks. No space before a mark. No semicolon between sentences. | Match half-width marks, spaces and semicolons. |
| 6.5 / 6.6 Paragraph | One topic per paragraph, six sentences maximum. | Count sentences. |
| 1.5 cat. 10 / 1.6 Exact text | Quotations, formulas, code, identifiers, numbers and units stay as given. | Manual check. |

## 2. Ten checks

1. **Comma stacking.** Four or more commas in one sentence means at least five
   clauses. Split it into two sentences, or rewrite it as two sentences plus a
   colon list.
2. **Shell verbs.** 「对结果进行分析」 becomes 「分析结果」. 「进行优化」 becomes
   「优化」. 「开展研究」 becomes 「研究」. Do not delete the verb: the reader has to
   jump one more layer.
3. **Shell passive.** 「系统被部署」 and 「性能得到提升」 hide the actor. Write
   「我们把系统部署在 8 个节点上」 and 「吞吐量从 1.2 万次/秒升到 1.8 万次/秒」.
4. **Empty evaluation.** 「具有重要意义」「有效提升」「全面提升」「提供了有力支撑」
   carry no information. Replace them with a number, a unit and a comparison, or
   delete them.
5. **的 chains.** Three or more 的 in one sentence usually come from a literal
   translation of an English noun cluster. Split the sentence, or rewrite it as
   「A 的 B，B 用于 C」.
6. **Nominalization.** 「可扩展性程度」「稳定性水平」「进行了系统性的分析」 turn an
   action into a noun. Use the verb, or give the number.
7. **Connector skeleton.** 「首先／其次／再次／最后」「一方面／另一方面」
   「综上所述」 often mark a list whose content is parallel. When the order is
   real, use numbered steps. Otherwise write the cause and the effect.
8. **Punctuation.** Chinese sentences use full-width marks, with no space before
   a mark. Half-width commas, colons and question marks inside Chinese are the
   most common error.
9. **Term drift.** One concept becomes 「调度器」, then 「调度模块」, then
   「调度组件」. Define on first use, then use the first form only.
10. **Paragraph.** One topic per paragraph. Split after six sentences. The first
    sentence gives the result. Do not start with background.

## 3. Before and after

**Long modifier.** Before: 基于深度学习的面向大规模异构集群的负载预测方法。 After:
我们提出一种负载预测方法。该方法用图神经网络建模，面向大规模异构集群。

**Shell verb.** Before: 本文对该方法进行了系统的分析与验证。 After:
我们分析并验证了该方法。

**Shell passive.** Before: 系统被部署在 8 个节点上，吞吐量得到了显著提升。 After:
我们把系统部署在 8 个节点上。吞吐量从 1.2 万次/秒升到 1.8 万次/秒。

**Empty evaluation.** Before: 该方法有效提升了系统性能，具有重要意义。 After:
在 10 万请求的压测中，P99 从 210 ms 降到 140 ms。

**的 chain.** Before: 面向异构集群的负载均衡的任务调度的延迟优化。 After:
我们优化任务调度的延迟，调度在异构集群上做负载均衡。

**Connector skeleton.** Before: 首先，我们收集数据；其次，我们训练模型；最后，
我们评估结果。 After: 分三步：收集数据、训练模型、评估结果。每一步的产物交下一步使用。

**Cause and effect split.** Before: 由于调度器不考虑网络局部性，导致跨机架流量上升，
因此我们在调度器中加入了局部性策略。 After: 调度器不考虑网络局部性。这带来跨机架流量。
我们加入局部性策略。

**Nominalization.** Before: 该系统的可扩展性程度和稳定性水平得到了全面提升。 After:
系统从 8 个节点扩到 64 个节点，吞吐量线性增长，错误率保持在 0.1% 以下。

## 4. Punctuation and mixed text

- Use full-width marks: `，。；：？！（）「」` or `“”`.
- No space before a mark. No repeated space after it.
- One space between a number and its unit: 42 ms, 1.8 GB, 3 个数据集. Keep it
  consistent.
- One space between an English term and Chinese characters: 用 Transformer 模型，
  基于 Python 的实现. Keep it consistent.
- At most one dash per paragraph. Do not use it in place of a comma.
- Do not join two complete sentences with a semicolon. Write two sentences.
- Use a colon only to introduce a list or an explanation. A complete sentence may
  follow it.

## 5. Do not transfer mechanically

- **Dictionary.** Chinese has no 900-word list. 进行 is not banned. Delete it only
  when it replaces a verb.
- **Spelling.** American spelling does not apply.
- **Passive.** Chinese marks the passive by meaning: 问题已解决，数据已清洗。 Do not
  add 被. Use 被 only when the receiver needs emphasis.
- **Word order.** Chinese allows a topic-comment sentence: 这个模型，我们训练了三轮。
  Do not force subject-verb-object. The STE active-voice rule targets a missing
  actor, not word order.
- **Part of speech.** Chinese parts of speech are flexible. 备份 is both a noun and
  a verb. STE 1.7 applies only when the ambiguity matters.

## 6. Thresholds and scope

40 characters, 55 characters, four commas and three 的 are heuristics. They
estimate the English 20/25-word caps. They are not standard values. A paper may
relax the cap to 60 characters, but one sentence still carries one claim. The
checker reports questions, not verdicts.
