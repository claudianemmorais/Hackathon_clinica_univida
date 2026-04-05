# 🏥 UniVida - Sistema de Gestão Clínica

Sistema desenvolvido para o Hackathon. Foi desenvolvido um pseudo sistema, focado em agendamento e gerenciamento de consultas médicas com três níveis de acesso: Paciente, Médico e Atendente.

## 🚀 Funcionalidades

- **Paciente:** Realiza agendamentos escolhendo especialidade/médico e visualiza seu histórico de consultas.
- **Médico:** Acessa uma agenda personalizada com os dados dos pacientes e observações clínicas.
- **Atendente:** Gestão completa de todos os agendamentos do sistema, com permissão para editar e filtrar buscas.

## 🛠️ Tecnologias Utilizadas

- **Backend:** Django (Python 3.11)
- **Banco de Dados:** PostgreSQL (Persistente)
- **Servidor Web/Proxy:** Nginx
- **Containerização:** Docker & Docker Compose

## 🏗️ Infraestrutura (Requisitos Técnicos)
O projeto roda em uma arquitetura de **3 containers** independentes:
1. **Web:** Container Python rodando a aplicação Django.
2. **DB:** Container PostgreSQL para armazenamento de dados.
3. **Nginx:** Atuando como servidor de arquivos estáticos e proxy reverso.

## 📦 Como rodar o projeto localmente
Certifique-se de ter o [Docker Desktop](https://www.docker.com/products/docker-desktop/) instalado.

1. **Clone o repositório:**
   git clone https://github.com/claudianemmorais/Hackathon_clinica_univida.git
   
2. **Entre na pasta**
    cd hackathon_clinica_UniVida

3. **Suba o ambiente**
    docker-compose up --build

4. **Em outro terminal, execute as migrações**
    docker-compose exec web python manage.py migrate
    