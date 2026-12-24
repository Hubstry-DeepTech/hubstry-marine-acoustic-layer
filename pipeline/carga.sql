-- Tudo ou nada. Confere as tabelas temporárias, insere em uma transação e confere de novo antes do COMMIT.
-- Qualquer ASSERT que falhe encerra a consulta, e o BigQuery desfaz a transação aberta.
DECLARE manifesto STRING;

ASSERT (SELECT COUNT(*) FROM `hmal_tmp.pacotes`) = 1 AS 'pacote: contagem';
ASSERT (SELECT COUNT(*) FROM `hmal_tmp.fontes`) = 1 AS 'fonte: contagem';
ASSERT (SELECT COUNT(*) = @gravacoes AND COUNT(DISTINCT gravacao_id) = @gravacoes FROM `hmal_tmp.gravacoes`)
  AS 'gravações: contagem ou unicidade';
ASSERT (SELECT COUNT(*) = @anotacoes AND COUNT(DISTINCT anotacao_id) = @anotacoes FROM `hmal_tmp.anotacoes`)
  AS 'anotações: contagem ou unicidade';
ASSERT (SELECT COUNT(*) = @gravacoes AND COUNT(DISTINCT gravacao_id) = @gravacoes FROM `hmal_tmp.splits`)
  AS 'splits: contagem ou unicidade';
ASSERT (SELECT COUNT(*) FROM `hmal_tmp.anotacoes` JOIN `hmal_tmp.gravacoes` USING (gravacao_id)) = @anotacoes
  AS 'anotação sem gravação';
ASSERT (SELECT COUNT(*) FROM `hmal_tmp.splits` JOIN `hmal_tmp.gravacoes` USING (gravacao_id)) = @gravacoes
  AS 'split sem gravação';
ASSERT (SELECT LOGICAL_AND(sha256_snapshot = @sha256) FROM `hmal_tmp.pacotes`) AS 'pacote: SHA-256';
ASSERT NOT EXISTS (
  SELECT sha256 FROM `hmal_tmp.gravacoes` GROUP BY sha256 HAVING COUNT(DISTINCT parte_origem) > 1)
  AS 'áudio idêntico no ajuste e no teste';
ASSERT NOT EXISTS (
  SELECT 1 FROM `hmal_tmp.anotacoes` a JOIN `hmal_tmp.gravacoes` g USING (gravacao_id)
  WHERE a.freq_min_hz < 0 OR a.freq_min_hz > a.freq_max_hz OR a.freq_min_hz >= g.taxa_hz / 2 OR a.fim <= a.inicio)
  AS 'anotação com frequência ou horário inválido';
SET manifesto = (
  SELECT TO_HEX(SHA256(STRING_AGG(CONCAT(sha256, '  ', caminho_no_pacote, '\n'), '' ORDER BY caminho_no_pacote)))
  FROM `hmal_tmp.gravacoes`);
ASSERT (SELECT LOGICAL_AND(manifesto_sha256 = manifesto) FROM `hmal_tmp.splits`) AS 'hash das gravações';

BEGIN TRANSACTION;
ASSERT NOT EXISTS (SELECT 1 FROM `hmal_cc_by.pacotes` WHERE pacote_id = @pacote) AS 'pacote já carregado';
INSERT INTO `hmal_cc_by.fontes` SELECT * FROM `hmal_tmp.fontes`;
INSERT INTO `hmal_cc_by.gravacoes` SELECT * FROM `hmal_tmp.gravacoes`;
INSERT INTO `hmal_cc_by.anotacoes` SELECT * FROM `hmal_tmp.anotacoes`;
INSERT INTO `hmal_cc_by.splits` SELECT * FROM `hmal_tmp.splits`;
INSERT INTO `hmal_cc_by.pacotes` SELECT * FROM `hmal_tmp.pacotes`;
ASSERT (SELECT COUNT(*) FROM `hmal_cc_by.gravacoes` WHERE pacote_id = @pacote) = @gravacoes AS 'final: gravações';
ASSERT (SELECT COUNT(*) FROM `hmal_cc_by.anotacoes` WHERE STARTS_WITH(anotacao_id, CONCAT(@pacote, '/'))) = @anotacoes
  AS 'final: anotações';
ASSERT (SELECT COUNT(*) FROM `hmal_cc_by.splits` WHERE versao_split = @versao_split) = @gravacoes AS 'final: splits';
COMMIT TRANSACTION;
