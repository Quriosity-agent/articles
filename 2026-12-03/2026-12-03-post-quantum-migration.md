# 美国催促迁移后量子密码，是因为 AI 破解了 RSA 吗？

[English](2026-12-03-post-quantum-migration-en.md) · 2026 年 12 月 3 日 · [宝玉的原帖](https://x.com/dotey/status/2128360975019475091)

**美国政府确认收到了 AI 公司关于部分现用密码系统的新发现，但没有宣布 RSA-2048 被破解。** 12 月 2 日，[美国国家网络总监办公室、NSA 和 CISA 的联合声明](https://www.nsa.gov/Press-Room/Press-Releases-Statements/Press-Release-View/Article/4662453/joint-statement-from-oncd-nsa-and-cisa-on-recent-advances-in-cryptographic-and/)同时给出两个判断：这些发现影响部分密码系统的安全；据政府与企业当时的评估，它们尚未构成既紧迫又广泛的威胁。声明没有披露是哪种算法、需要多少算力，也没说有人已经能解密普通用户的通信。拿它推算“离破解还有几年”，缺的恰恰是计算所需的那些数字。

## 为什么既不宣布破解，又要立即行动？

想象一家医院今天传输一份需要保密十年的病历。即使明年换了新算法，也无法收回别人今天可能已经保存的密文。再看机房里的一台网关：如果它只认出厂时写入硬件的固件签名算法，网站升级完成，并不会让它学会验证另一种签名。这两笔账分别取决于**数据要保密多久**和**设备有多难换**，都不要求我们先猜中某种算法失守的日期。

![迁移示意：新连接可以升级，先前留存的密文不会随之更新](imgs/post-quantum-migration/timeline.svg)

[NSA 给国家安全系统运营者和供应商的通告](https://www.nsa.gov/Press-Room/Press-Releases-Statements/Press-Release-View/Article/4662430/nsa-advises-immediate-transition-to-post-quantum-cryptography-to-protect-nation/)专门提醒了这两个问题：已有对手收集密文以待以后解密；有些固件签名机制和硬件信任根在采购后很难升级。三部门回答的是“目前已知威胁有多普遍”，NSA 给系统负责人的问题是“再等一个采购周期，会留下哪些改不了的设备”。两种判断并不矛盾。

## 三种声音，三种证据

| 谁在说 | 可以据此确认什么 |
| --- | --- |
| [美国三部门](https://www.nsa.gov/Press-Room/Press-Releases-Statements/Press-Release-View/Article/4662453/joint-statement-from-oncd-nsa-and-cisa-on-recent-advances-in-cryptographic-and/) | 有企业向政府披露了发现。公开声明未指名受影响的算法，也没说是哪家公司作出的发现。 |
| [Amazon、Anthropic、Apple、Cloudflare、Google、Microsoft、OpenAI 和 Oracle](https://www.anthropic.com/news/joint-statement-post-quantum-cryptography) | 八家公司共同支持加快采用 NIST 后量子标准。签署这份声明不等于各自独立验证了同一项破解。 |
| [密码学工程师 Filippo Valsorda](https://words.filippo.io/nsa-advisory/) | 他从 NSA 要求盘点的曲线和允许的过渡方案，推测某些 256 位椭圆曲线可能比原先认为的弱得多。这是具名专家的判断，不是 NSA 公布了针对这些曲线的攻击结果。 |

同理，不能把这份声明自动接到此前的格密码论文上。那篇论文是否就是此次披露的一部分，联合声明没有说；论文讨论某个数学问题与生产系统已经失守也是两件事。此前的[论文核查](../2026-12-01/2026-12-01-lattice-paper-title-hashes.md)谈的是前一个问题。

## 企业先查两条链，个人不必自己选算法

管网站和 VPN 的人，可以从一次真实连接查起：客户端到入口用了什么方式建立密钥，入口到后端又用了什么？[ML-KEM](https://csrc.nist.gov/pubs/fips/203/final)解决的是双方怎样建立共享秘密。它不是用来给固件签名的，也不会因为浏览器支持了它，就自动覆盖后端连接。

负责设备或软件发布的人，要查的是另一条链：更新包由谁签名，设备用什么验证，老设备能不能接受新的信任根？[ML-DSA](https://csrc.nist.gov/pubs/fips/204/final)用于生成和验证数字签名。向供应商索要**支持版本、实际启用条件、旧设备升级路径**，比只问一句“支持后量子吗”更有用。

如果你只是用手机发邮件或浏览网页，保持系统、浏览器和常用应用更新即可；这不等于每个服务都已经完成迁移。真正需要今天作决定的，是下个月要买一批长期服役设备的人：**不必知道 RSA 哪一天会被破解，也可以要求这批设备以后换得了算法。**
