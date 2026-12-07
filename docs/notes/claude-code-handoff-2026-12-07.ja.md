# 2026-12-07 のハンドオフ

[English](claude-code-handoff-2026-12-07.md)

2026-12-07 に保守者の依頼で、コミット `17d4e53` の時点で、クラウドの作業環境の Claude Opus 5.5 のセッションが書きました。kirimasim シリーズの公開リポジトリのレビューを受けたもので、保守者はおすすめの方針を選び（「おすすめで」）、変更のプッシュを依頼しました。[CLAUDE.md](../../CLAUDE.ja.md) がこのノートより優先します。

## レビューがここで変えたこと

- README に kirimasim シリーズの表を足しました。シリーズのすべてのリポジトリと、kirimasim の[一緒に動かした版](https://github.com/kurochan001/kirimasim/blob/main/docs/COMPATIBILITY.ja.md)へリンクします。
- 新しいファイル：`SECURITY.md` とその日本語版、このノート。
- 未実施：`SECURITY.md` が求める非公開の脆弱性報告は、まだ無効です。このセッションはリポジトリの設定を変えられなかったので、保守者が設定の Code security で有効にします。
- kirimasim-regress は、このリポジトリを新しい名前で呼ぶようになりました。以前は lsi-verification-method と呼んでいました。
- `python3 tools/check_docs.py` を実行しました。CLAUDE.md のほかの検査は、例もツールも変えていないので実行していません。

## 残っていること

- H1：行動規範がありません。シリーズのほかのリポジトリは Contributor Covenant 2.1 を使っており、その執行の節は連絡先として電子メールアドレスを書いています。CLAUDE.md は追跡するファイルに電子メールアドレスを入れないとしているので、先に保守者が決めます。kirimasim のルールが `CODE_OF_CONDUCT.md` について認めているように、ここでもその連絡先を認めるか、別の連絡先にするかです。そのうえで、ほかのリポジトリと同じく公式の出典から本文を取得するか、kirimasim のものを写します。
- H2：`CONTRIBUTING.md` も Issue フォームもありません。何を受け付けるか（たとえば例や文書の誤りの報告）、`CONTRIBUTING.md` とその日本語版、シリーズの投稿方針（商用シミュレータの出力や規格の本文を載せない）を持つ日英の `.github/ISSUE_TEMPLATE/` のフォームを提案し、本文について保守者の承認を待ちます。
- H3：ワークフロー「Kirimasim latest」が `main` ではなく kirimasim のリリースを動かすようになったら、kirimasim の互換表のこのリポジトリの行を直します。
