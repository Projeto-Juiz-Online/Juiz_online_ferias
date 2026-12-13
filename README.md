# Online Judge (Juiz Online)

[🇧🇷 Português](#-português) · [🇺🇸 English](#-english)

**Live Demo:** [https://juiz.gabrielssegatto.com.br/](https://juiz.gabrielssegatto.com.br/)

![Painel do usuário — Online Judge](docs/img/Tela_inicio.webp)
![Tela de submissão de código — Online Judge](docs/img/submissao-codigo.webp)

---

## 🇧🇷 Português

Plataforma web de avaliação automatizada de código inspirada em **HackerRank**, **Beecrowd** e **LeetCode**, desenvolvida em dupla com foco em arquitetura em camadas, execução isolada em contêineres e hospedagem própria.

A plataforma permite cadastro/autenticação de usuários, criação e resolução de problemas, participação em torneios, ranking e correção automática em **5 linguagens** (**Python, C, C++, Java e C#**).

### Arquitetura e Isolamento de Execução

```mermaid
flowchart LR
  A["1. Navegador<br/>(Editor de código)"] --> B["2. Cloudflare Tunnel<br/>(cloudflared → 127.0.0.1)"]
  B --> C["3. Aplicação Flask<br/>(Auth, Fila & Casos de Teste)"]
  C --> D["4. Contêiner Docker Descartável<br/>(docker run --rm + timeout)"]
  D --> E["5. Veredito<br/>(AC / WA / TLE / RE)"]
```

- **Segurança no Runner:** cada submissão roda em um contêiner descartável (`docker run --rm`) com imagem dedicada por linguagem e limite de tempo, protegendo o servidor host.
- **Publicação sem portas expostas:** a aplicação escuta apenas em `127.0.0.1` no servidor Debian e é publicada externamente via **Cloudflare Tunnel**.

### Tecnologias Utilizadas
- **Back-end:** Python 3, Flask, SQLAlchemy, execução isolada em Docker
- **Front-end:** HTML5, CSS3, JavaScript, Bootstrap
- **Infraestrutura:** Debian Linux, Docker, Cloudflare Tunnel

### Como Rodar Localmente

```bash
git clone https://github.com/Projeto-Juiz-Online/Juiz_online_ferias.git
cd Juiz_online_ferias

python3 -m venv venv
source venv/bin/activate       # Linux/macOS
# venv\Scripts\activate        # Windows

pip install -r requirements.txt
flask run
```

Acesse `http://127.0.0.1:5000`. *(Para correção via contêineres, é necessário ter o Docker instalado e as imagens da pasta `docker/` construídas.)*

---

## 🇺🇸 English

Self-hosted automated code evaluation platform inspired by **HackerRank** and **LeetCode**, built as a pair project focused on layered MVC architecture, containerized execution isolation, and self-hosted Linux deployment.

- **Features:** user authentication, problem bank, tournaments, leaderboards, and automated grading across **5 languages** (**Python, C, C++, Java, and C#**).
- **Execution Isolation:** untrusted user submissions run inside ephemeral per-language Docker containers (`docker run --rm`) with strict execution timeouts.
- **Zero-Open-Port Hosting:** the Flask service binds strictly to `127.0.0.1` on a Debian home server and is exposed externally through **Cloudflare Tunnel**.

### Stack
`Python 3` · `Flask` · `SQLAlchemy` · `Docker` · `Bootstrap` · `Debian Linux` · `Cloudflare Tunnel`

---

## Equipe / Authors

- **[Gabriel Soares Segatto](https://github.com/GabrielSSegatto)** — [Portfólio](https://www.gabrielssegatto.com.br/)
- **[Eduardo Jesus Dal Pizzol](https://github.com/Edupizzol)**
