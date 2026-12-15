-- Torna o escalão obrigatório nas classificações (deixa de existir classificação geral).
-- As classificações gerais existentes são eliminadas.

DELETE FROM classificacao WHERE escalao_id IS NULL;

ALTER TABLE classificacao
    MODIFY COLUMN escalao_id INT NOT NULL,
    DROP FOREIGN KEY fk_classificacao_escalao,
    ADD CONSTRAINT fk_classificacao_escalao FOREIGN KEY (escalao_id) REFERENCES escalao(id) ON DELETE CASCADE ON UPDATE CASCADE;
