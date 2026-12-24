-- Uma palavra: vazio, completo ou inconsistente. Só leitura.
-- "completo" exige contagens, unicidade, ligações entre tabelas e o hash de cada gravação, refeito a partir do banco.
WITH p AS (SELECT * FROM `hmal_cc_by.pacotes` WHERE pacote_id = @pacote),
g AS (SELECT * FROM `hmal_cc_by.gravacoes` WHERE pacote_id = @pacote),
a AS (SELECT * FROM `hmal_cc_by.anotacoes` WHERE STARTS_WITH(anotacao_id, CONCAT(@pacote, '/'))),
s AS (SELECT * FROM `hmal_cc_by.splits` WHERE versao_split = @versao_split),
f AS (SELECT * FROM `hmal_cc_by.fontes` WHERE fonte_id = @fonte),
n AS (
  SELECT
    (SELECT COUNT(*) FROM p) AS pacotes, (SELECT COUNT(*) FROM g) AS gravacoes, (SELECT COUNT(*) FROM a) AS anotacoes,
    (SELECT COUNT(*) FROM s) AS splits, (SELECT COUNT(*) FROM f) AS fontes),
m AS (
  SELECT TO_HEX(SHA256(STRING_AGG(CONCAT(sha256, '  ', caminho_no_pacote, '\n'), '' ORDER BY caminho_no_pacote))) AS hash
  FROM g)
SELECT
  CASE
    WHEN n.pacotes + n.gravacoes + n.anotacoes + n.splits + n.fontes = 0 THEN 'vazio'
    WHEN n.pacotes = 1 AND n.fontes = 1 AND n.gravacoes = @gravacoes AND n.anotacoes = @anotacoes
      AND n.splits = @gravacoes
      AND (SELECT LOGICAL_AND(sha256_snapshot = @sha256) FROM p)
      AND (SELECT COUNT(DISTINCT gravacao_id) FROM g) = @gravacoes
      AND (SELECT COUNT(DISTINCT anotacao_id) FROM a) = @anotacoes
      AND (SELECT COUNT(DISTINCT gravacao_id) FROM s) = @gravacoes
      AND (SELECT COUNT(*) FROM a JOIN g USING (gravacao_id)) = @anotacoes
      AND (SELECT COUNT(*) FROM s JOIN g USING (gravacao_id)) = @gravacoes
      AND (SELECT LOGICAL_AND(manifesto_sha256 = m.hash) FROM s CROSS JOIN m)
      THEN 'completo'
    ELSE 'inconsistente'
  END AS estado
FROM n;
