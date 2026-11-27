MINI REDE SOCIAL - VERSAO MYSQL

1. Requisitos
- Python 3.10 ou superior.
- MySQL Server ligado.
- MySQL Workbench ou phpMyAdmin (opcional, para visualizar o banco).

2. Criar o banco
No MySQL Workbench, abra uma consulta SQL e execute o conteúdo de database.sql:

CREATE DATABASE IF NOT EXISTS mini_rede_social
CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE mini_rede_social;

Importante: db.create_all() cria as TABELAS, mas o banco precisa existir antes.

3. Configurar a conexão
Por padrão, app.py usa:
- usuário: root
- senha: vazia
- host: localhost
- porta: 3306
- banco: mini_rede_social

Se seu MySQL tiver senha, defina a variável MYSQL_PASSWORD antes de iniciar.
No PowerShell, para a sessão atual:
$env:MYSQL_USER="root"
$env:MYSQL_PASSWORD="SUA_SENHA"
$env:MYSQL_HOST="localhost"
$env:MYSQL_PORT="3306"
$env:MYSQL_DATABASE="mini_rede_social"

Se o usuário/porta forem diferentes, ajuste as variáveis acima.

4. Instalar dependências
Abra o terminal dentro da pasta do projeto e execute:
py -m pip install -r requirements.txt

5. Executar
py app.py

Acesse http://localhost:5000

6. Onde ficam os dados?
Os dados ficam no servidor MySQL, no banco mini_rede_social.
Tabelas:
- usuario
- post
- mensagem

As imagens continuam como arquivos em static/uploads; o MySQL guarda o nome do arquivo e os dados da publicação.

7. Horário
As datas são geradas no Python usando ZoneInfo("America/Sao_Paulo").
O MySQL guarda DATETIME como horário local de Brasília (sem fuso anexado).

8. Teste
- Cadastre dois usuários em navegadores diferentes ou janelas anônimas.
- Entre com os dois.
- Abra o chat e envie mensagens.
- Atualize a página: o histórico deve continuar aparecendo.
- No Workbench, execute:
  USE mini_rede_social;
  SELECT * FROM usuario;
  SELECT * FROM post;
  SELECT * FROM mensagem;

OBSERVAÇÃO
Esta é uma aplicação didática local. Para publicação real, configure SECRET_KEY
segura, use HTTPS e adicione proteção CSRF aos formulários.
