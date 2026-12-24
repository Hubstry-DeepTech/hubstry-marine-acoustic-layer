-- Uma palavra: vazio, completo ou inconsistente. Só leitura. Sem ponto e vírgula no fim: carga.sql inclui este arquivo
-- dentro da transação, para que a regra antes do COMMIT e a da reexecução sejam a mesma.
--
-- "completo" cobre as cinco tabelas: contagem, unicidade, ligações, hash do pacote, hash das gravações refeito a partir
-- das linhas, licença, papel de cada split e regras de rótulo, frequência e horário das anotações.
-- Não cobre os arquivos no Cloud Storage, conferidos por acervo.sh.
WITH p AS (SELECT * FROM `hmal_cc_by.pacotes` WHERE pacote_id = @pacote),
f AS (SELECT * FROM `hmal_cc_by.fontes` WHERE fonte_id = @fonte),
g AS (SELECT * FROM `hmal_cc_by.gravacoes` WHERE pacote_id = @pacote),
a AS (SELECT * FROM `hmal_cc_by.anotacoes` WHERE STARTS_WITH(anotacao_id, CONCAT(@pacote, '/'))),
s AS (SELECT * FROM `hmal_cc_by.splits` WHERE versao_split = @versao_split),
n AS (
  SELECT
    (SELECT COUNT(*) FROM p) AS pacotes, (SELECT COUNT(*) FROM f) AS fontes, (SELECT COUNT(*) FROM g) AS gravacoes,
    (SELECT COUNT(*) FROM a) AS anotacoes, (SELECT COUNT(*) FROM s) AS splits),
m AS (
  SELECT TO_HEX(SHA256(STRING_AGG(CONCAT(sha256, '  ', caminho_no_pacote, '\n'), '' ORDER BY caminho_no_pacote))) AS hash
  FROM g)
SELECT
  CASE
    WHEN n.pacotes + n.fontes + n.gravacoes + n.anotacoes + n.splits = 0 THEN 'vazio'
    WHEN n.pacotes = 1 AND n.fontes = 1 AND n.gravacoes = @gravacoes AND n.anotacoes = @anotacoes
      AND n.splits = @gravacoes
      AND (SELECT COUNT(DISTINCT gravacao_id) FROM g) = @gravacoes
      AND (SELECT COUNT(DISTINCT anotacao_id) FROM a) = @anotacoes
      AND (SELECT COUNT(DISTINCT gravacao_id) FROM s) = @gravacoes
      AND (SELECT COUNT(*) FROM p WHERE sha256_snapshot = @sha256 AND md5_origem = @md5 AND fonte_id = @fonte) = 1
      AND (SELECT COUNT(*) FROM f WHERE licenca = 'CC BY 4.0' AND uso_comercial_permitido
        AND doi = '10.5281/zenodo.18832958') = 1
      AND (SELECT hash FROM m) = @manifesto
      AND NOT EXISTS (SELECT 1 FROM g WHERE fonte_id != @fonte OR NOT uso_comercial_permitido OR taxa_hz <= 0
        OR duracao_s <= 0)
      AND NOT EXISTS (SELECT sha256 FROM g GROUP BY sha256 HAVING COUNT(DISTINCT parte_origem) > 1)
      AND (SELECT COUNT(*) FROM s JOIN g USING (gravacao_id) WHERE s.manifesto_sha256 = @manifesto
        AND s.papel = CASE g.parte_origem WHEN 'train' THEN 'ajuste' WHEN 'validation' THEN 'teste' END) = @gravacoes
      AND (SELECT COUNT(*) FROM a JOIN g USING (gravacao_id)
        WHERE a.rotulo IN ('bma', 'bmb', 'bmz', 'bmd', 'bpd', 'bp20', 'bp20plus')
        AND a.freq_min_hz >= 0 AND a.freq_min_hz <= a.freq_max_hz AND a.freq_min_hz < g.taxa_hz / 2
        AND UNIX_MILLIS(a.fim) > UNIX_MILLIS(a.inicio)
        AND UNIX_MILLIS(a.fim) > UNIX_MILLIS(g.inicio)
        AND UNIX_MILLIS(a.inicio) < UNIX_MILLIS(g.inicio) + g.duracao_s * 1000) = @anotacoes
      AND (SELECT COUNT(*) FROM a JOIN g USING (gravacao_id) WHERE a.freq_max_hz > g.taxa_hz / 2)
        = (SELECT COUNT(*) FROM a WHERE STRPOS(COALESCE(ressalva, ''), 'acima de Nyquist') > 0)
      THEN 'completo'
    ELSE 'inconsistente'
  END AS estado
FROM n
