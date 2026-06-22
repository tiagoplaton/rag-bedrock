# AWS Three-Tier Architecture with High Availability

![Status](https://img.shields.io/badge/Status-Concluído-success)
![AWS](https://img.shields.io/badge/AWS-Solutions%20Architect-orange)
![Segurança](https://img.shields.io/badge/Foco-Segurança%20da%20Informação-blue)

Projeto de arquitetura de três camadas na AWS com alta disponibilidade, segurança em profundidade e tolerância a falhas. Desenvolvido como parte da minha transição de carreira para Arquiteto de Soluções AWS, com foco em boas práticas de segurança da informação.

---

## Visão Geral da Arquitetura

```
Internet
    │
    ▼
[ALB Externo] ── WAF
    │
    ├── Subnet Pública A (AZ-a)   ── EC2 Web Server
    └── Subnet Pública B (AZ-b)   ── EC2 Web Server
                │
           [ALB Interno]
                │
    ├── Subnet Privada A (AZ-a)   ── EC2 App Server
    └── Subnet Privada B (AZ-b)   ── EC2 App Server
                │
    ├── Subnet Isolada A (AZ-a)   ── RDS Primary
    └── Subnet Isolada B (AZ-b)   ── RDS Standby (Multi-AZ)
```

---

## Componentes

### Rede (VPC)

| Recurso | CIDR / Detalhe | Finalidade |
|---|---|---|
| VPC | 10.0.0.0/16 | Rede isolada principal |
| Subnet Pública A | 10.0.1.0/24 | Camada web — AZ us-east-1a |
| Subnet Pública B | 10.0.2.0/24 | Camada web — AZ us-east-1b |
| Subnet Privada A | 10.0.3.0/24 | Camada app — AZ us-east-1a |
| Subnet Privada B | 10.0.4.0/24 | Camada app — AZ us-east-1b |
| Subnet Isolada A | 10.0.5.0/24 | Camada dados — AZ us-east-1a |
| Subnet Isolada B | 10.0.6.0/24 | Camada dados — AZ us-east-1b |
| Internet Gateway | — | Acesso à internet para subnets públicas |
| NAT Gateway | Subnet Pública A | Acesso de saída para subnets privadas |

### Camada 1 — Web (Pública)

Responsável por receber o tráfego da internet e distribuí-lo para os servidores de aplicação.

- **ALB Externo (internet-facing):** distribui o tráfego entre os servidores web nas duas AZs
- **EC2 Web Servers:** instâncias em cada Availability Zone para garantir disponibilidade
- **WAF (Web Application Firewall):** proteção contra ataques comuns (SQL Injection, XSS, etc.)

### Camada 2 — Aplicação (Privada)

Sem acesso direto à internet. Recebe requisições apenas pelo ALB interno.

- **ALB Interno:** distribui o tráfego entre os servidores de aplicação
- **EC2 App Servers:** processam a lógica de negócio, isolados da internet
- **NAT Gateway:** permite atualizações e comunicação de saída sem expor as instâncias

### Camada 3 — Dados (Isolada)

Sem rota para a internet. Acessível apenas pela camada de aplicação via Security Group.

- **RDS Multi-AZ:** banco de dados com replicação síncrona automática entre AZs
- **Failover automático:** em caso de falha na AZ primária, a standby assume em minutos

---

## Decisões de Segurança

### Princípio do Menor Privilégio (IAM)

Cada instância EC2 possui uma IAM Role com apenas as permissões necessárias para sua função. Nenhuma credencial é armazenada nas instâncias.

### Segmentação de Rede

As três camadas estão em subnets distintas com tabelas de rota separadas, seguindo o princípio de **defesa em profundidade**:

- Subnets públicas: acessíveis pela internet via IGW
- Subnets privadas: sem rota para a internet, saída apenas via NAT GW
- Subnets isoladas: sem rota de entrada ou saída para a internet

### Security Groups (Firewall Stateful)

```
ALB Externo:
  Entrada: 443 (HTTPS) de 0.0.0.0/0
  Saída:   80 para Security Group dos Web Servers

Web Servers:
  Entrada: 80 apenas do Security Group do ALB Externo
  Saída:   80 para Security Group do ALB Interno

App Servers:
  Entrada: 80 apenas do Security Group do ALB Interno
  Saída:   3306 para Security Group do RDS

RDS:
  Entrada: 3306 apenas do Security Group dos App Servers
  Saída:   nenhuma
```

### Monitoramento e Detecção de Ameaças

| Serviço | O que monitora |
|---|---|
| **CloudTrail** | Todas as chamadas de API na conta AWS (quem fez o quê e quando) |
| **GuardDuty** | Comportamentos suspeitos, reconhecimento de rede, credenciais comprometidas |
| **AWS Config** | Conformidade das configurações com as políticas definidas |
| **VPC Flow Logs** | Logs de tráfego de rede (aceito e rejeitado) |

---

## Alta Disponibilidade

Este projeto garante alta disponibilidade por meio de três estratégias:

**Multi-AZ em todas as camadas:** cada componente está replicado em pelo menos duas Availability Zones. Uma falha completa em uma AZ não derruba o serviço.

**Load Balancers com Health Checks:** os ALBs monitoram continuamente a saúde das instâncias e removem automaticamente instâncias não responsivas do pool.

**RDS Multi-AZ com failover automático:** a réplica standby recebe as transações de forma síncrona. Em caso de falha, o DNS é atualizado para apontar para a standby em cerca de 1-2 minutos.

---

## Pré-requisitos para Reproduzir

- Conta AWS ativa (Free Tier é suficiente para testes)
- Permissões de administrador ou IAM Role com acesso a VPC, EC2, RDS, IAM e WAF
- Conhecimento básico do console AWS

---

## Como Reproduzir

1. Criar a VPC com o CIDR `10.0.0.0/16` e habilitar DNS hostnames
2. Criar as 6 subnets (2 públicas, 2 privadas, 2 isoladas) distribuídas nas AZs
3. Criar e anexar o Internet Gateway à VPC
4. Criar o NAT Gateway em uma subnet pública com Elastic IP
5. Configurar as tabelas de rota para cada tipo de subnet
6. Criar os Security Groups conforme as regras descritas acima
7. Lançar as instâncias EC2 nas subnets correspondentes
8. Criar os Application Load Balancers (externo e interno) com seus Target Groups
9. Criar a instância RDS com Multi-AZ habilitado no grupo de subnets isoladas
10. Ativar CloudTrail, GuardDuty e habilitar WAF no ALB externo

---

## Aprendizados

Este projeto me permitiu aplicar na prática conceitos fundamentais de arquitetura em nuvem e segurança:

- A diferença real entre subnets públicas, privadas e isoladas vai além do nome — está nas tabelas de rota
- Security Groups funcionam como firewall stateful: basta liberar a entrada, a saída da resposta é automática
- Multi-AZ no RDS não é a mesma coisa que Read Replica — o foco é disponibilidade, não performance
- WAF e GuardDuty atuam em camadas diferentes: WAF filtra tráfego HTTP/S na borda; GuardDuty analisa comportamento em toda a conta

---

## Próximos Passos

- [ ] Implementar Auto Scaling Groups nas camadas web e app
- [ ] Adicionar CloudFront para distribuição de conteúdo estático com cache
- [ ] Configurar AWS Backup para o RDS
- [ ] Implementar o projeto como código usando AWS CloudFormation

---

## Sobre mim

Graduando em Segurança da Informação em transição de carreira para Arquitetura de Soluções AWS. Este projeto faz parte do meu portfólio prático de cloud.

[LinkedIn](https://linkedin.com/in/seu-perfil) • [GitHub](https://github.com/seu-usuario)
