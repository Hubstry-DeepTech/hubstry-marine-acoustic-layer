-- Insere o pacote e só confirma se as tabelas definitivas passarem na conferência completa de estado.sql.
-- Se um ASSERT falhar, a consulta termina com erro e o BigQuery desfaz a transação inteira.
--
-- O "tudo ou nada" vale para as cinco tabelas do BigQuery. Os arquivos do Cloud Storage são enviados antes, e uma tentativa
-- interrompida pode deixá-los lá: a próxima execução os confere e reaproveita.
BEGIN TRANSACTION;
ASSERT ({{ESTADO}}) = 'vazio' AS 'já há dados deste pacote';
INSERT INTO `hmal_cc_by.fontes` SELECT * FROM `hmal_tmp.fontes`;
INSERT INTO `hmal_cc_by.gravacoes` SELECT * FROM `hmal_tmp.gravacoes`;
INSERT INTO `hmal_cc_by.anotacoes` SELECT * FROM `hmal_tmp.anotacoes`;
INSERT INTO `hmal_cc_by.splits` SELECT * FROM `hmal_tmp.splits`;
INSERT INTO `hmal_cc_by.pacotes` SELECT * FROM `hmal_tmp.pacotes`;
ASSERT ({{ESTADO}}) = 'completo' AS 'a conferência completa não passou';
COMMIT TRANSACTION;
