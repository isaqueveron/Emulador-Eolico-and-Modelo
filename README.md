# 💨 WindTwin-HIL: Emulação de Aerogeradores e Gêmeo Digital em Tempo Real

## 📋 Descrição do Projeto
O **WindTwin-HIL** é uma plataforma de engenharia para emulação eletromecânica e desenvolvimento de **Gêmeos Digitais (Digital Twins)** aplicados a turbinas eólicas. O projeto resolve um problema crítico no desenvolvimento de energias renováveis: a validação de algoritmos de controle complexos (como MPPT de rastreamento e controle de passo) e a análise dinâmica do comportamento mecânico/elétrico sem a necessidade de acessar uma turbina eólica física real ou depender de túneis de vento dispendiosos.

Utilizando o conceito de **Hardware-in-the-Loop (HIL)**, o sistema acopla em tempo real um modelo matemático de uma turbina virtual a uma bancada física composta por um motor elétrico acionado por um inversor de frequência industrial e instrumentada com um torquímetro de alta precisão. Isso permite simular perfis complexos de vento (como rajadas naturais, degraus e velocidades constantes) e analisar instantaneamente a resposta dinâmica de velocidade, torque, potência gerada e transições elétricas do barramento.

---

## 🛠️ Tecnologias e Dependências

O núcleo do projeto foi construído utilizando Python estruturado, priorizando o processamento de sinais de forma determinística e controle de tempo real.

### Bibliotecas e Tecnologias Principais:
* **NumPy**: Utilizado para computação vetorial de alto desempenho, manipulação das matrizes de amostragem de dados (`.npy`) e cálculos algébricos das equações diferenciais da turbina.
* **Matplotlib (pyplot)**: Ferramenta responsável pela renderização dos gráficos dinâmicos de pós-processamento, permitindo a análise visual das curvas cinemáticas, torques, balanço energético e eficiência.
* **Módulo Time**: Utilizado para cronometragem precisa (`time.perf_counter()`), regulação das taxas de amostragem e cálculo de latências do sistema.

### Arquitetura de Módulos Desenvolvidos:
* `modelo_aerogerador.py`: Contém a classe `TurbinaVirtual`, que implementa as equações dinâmicas de aerodinâmica, inércia equivalente acoplada, perdas rotacionais por atrito, dinâmica indutiva da armadura do gerador e comportamento dinâmico do capacitor do barramento CC.
* `parametros.py`: Centraliza os parâmetros físicos e elétricos identificados previamente na bancada de testes por meio de ensaios específicos ou ajustes de modelo.
* `pid_module.py`: Implementa uma classe responsável pelo módulo que orquestra os controladores Proporcionais-Integrais-Derivativos (PID) no sistema.
* `driver_inversor_cfw11.py` & `driver_torquimetro.py`: Drivers desenvolvidos em nível de aplicação para prover comunicação serial robusta com o inversor industrial WEG e o hardware do torquímetro.
* `init_serial_devices.py`: Script auxiliar automatizado para escaneamento, filtragem e seleção dinâmica das portas COM/TTY associadas à instrumentação da bancada.

---

## 🔌 Configuração do Hardware (Apenas para o ensaio HIL completo)
> Garanta que o inversor de frequência **WEG CFW11** e o **torquímetro eletrônico** estejam energizados e conectados aos barramentos seriais (USB/RS485) do computador de controle antes de inicializar o script HIL.

---

## 📂 Detalhamento dos Scripts

### 1. `main_emulador_&_gemeo.py`
* **O que faz:** É o script mestre do sistema Hardware-in-the-Loop. Ele realiza a ponte em tempo real entre o modelo virtual e a bancada física. O script inicializa as conexões com o inversor e o torquímetro, injeta o perfil de velocidade de vento selecionado, lê o torque real medido pelo hardware, atualiza os estados da `TurbinaVirtual` e envia instantaneamente a nova referência de velocidade angular para o inversor de frequência industrial. Adicionalmente, computa estatísticas detalhadas sobre a latência de comunicação da bancada.
* **Comando para executar:**
    ```bash
    python "main_emulador_&_gemeo.py"
    ```

### 2. `main_gemeo_pid.py`
* **O que faz:** Script voltado para simulação numérica em malha fechada pura (*Pure Software Simulation*). Ele instancia o gêmeo digital (`TurbinaVirtual`) e aplica o controlador PID configurado em `pid_module.py` para simular as transições dinâmicas de vento, controle de passo (*pitch*) e respostas de potência, exportando as séries temporais em arquivos `.npy`. É essencial para testar novas estratégias de controle antes da validação em bancada.
* **Comando para executar:**
    ```bash
    python main_gemeo_pid.py
    ```

### 3. `modelo_aerogerador.py`
* **O que faz:** Encapsula a classe estrutural `TurbinaVirtual`. Modela fenômenos físicos complexos como a potência absorvida do vento ($P_{wind} = 0.5 \cdot \rho \cdot \pi R^2 \cdot v^3 \cdot C_p$), torque aerodinâmico, perdas por efeito Joule na armadura e cálculo dinâmico da tensão do capacitor de barramento. Também implementa a lógica das transições de estado automáticas do algoritmo MPPT (ex: acionamento e conexão de carga ao registrar tensões superiores a 90V por mais de 5 segundos). *Nota: Este script funciona como biblioteca de classes e não deve ser executado diretamente.*

### 4. `parametros.py`
* **O que faz:** Script de configuração estática contendo os coeficientes obtidos por identificação paramétrica experimental. Define parâmetros críticos do sistema como a constante de velocidade do gerador ($2.6757 \text{ V}\cdot\text{rad/s}$), offset de Força Eletromotriz ($9.5104\text{ V}$), inércia do rotor e os limites de segurança mecânica (`TAXA_VARIACAO_RPM_MAX = 100`). *Nota: Arquivo de configuração, não executável.*

---

## 📊 Resultados e Visualizações

Os resultados experimentais e numéricos estão divididos entre a validação integrada em bancada física (**HIL vs. Gêmeo Digital**) e a análise detalhada da **Simulação Digital em Malha Fechada (PID)**.

### 1. Validação Integrada: Bancada Física (HIL) vs. Gêmeo Digital

#### 📈 Comparação de Velocidade Angular do Gerador (HIL vs. Gêmeo Digital)
Ilustra a aderência temporal precisa entre a velocidade angular do eixo do gerador no Gêmeo Digital (`TWIN`) e a velocidade angular real desenvolvida e monitorada pelo motor/gerador na bancada física (`HW`) em malha fechada.
![Comparação de Velocidade Angular do Gerador (HIL vs Gêmeo Digital)](imagens/comparacao_velocidade_angular_hil.png)

#### ⚙️ Comparação de Torques no Eixo (HIL vs. Gêmeo Digital)
Demonstração das curvas temporais do torque de referência calculado pelo Gêmeo Digital frente ao torque real medido pelo torquímetro na bancada durante a emulação ativa.
![Comparação de Torques no Eixo (HIL vs Gêmeo Digital)](imagens/comparacao_torques_eixo_hil.png)

---

### 2. Simulação Digital em Malha Fechada (Gêmeo Digital + Controle PID)

#### 🌬️ Perfil do Vento e Controle de Passo (*Pitch*)
Apresenta o perfil estocástico de velocidade do vento aplicado à entrada do sistema e a atuação correspondente do controlador PID sobre o ângulo de passo das pás ($\beta$, em graus) para regulação de potência e velocidade.
![Perfil do Vento e Controle de Passo](imagens/perfil_vento_controle_passo.png)

#### 🔄 Resposta Cinemática e Força Eletromotriz
Compara a velocidade angular do gerador frente à velocidade ideal de operação e exibe a resposta da Força Eletromotriz (FEM) induzida filtrada ao longo da simulação.
![Resposta Cinemática](imagens/resposta_cinematica_digital.png)

#### 🔧 Dinâmica de Torques
Detalha o equilíbrio mecânico do sistema: o torque no eixo de alta velocidade comparado ao torque eletromagnético do gerador, bem como o torque aerodinâmico frente às parcelas de perdas por atrito (gerador e pás) e torque de aceleração/inércia.
![Dinâmica de Torques](imagens/dinamica_torques_digital.png)

#### ⚡ Sinais Elétricos e Potência
Apresenta a evolução temporal da corrente de armadura (A), a tensão no barramento CC (V) — evidenciando os chaveamentos de carga do MPPT no limiar de 90V — e o comparativo entre a potência absorvida do vento, a potência no eixo e a potência elétrica gerada (W).
![Sinais Elétricos e Potência](imagens/sinais_eletricos_potencia_digital.png)

#### 🔋 Análise Energética (Potências e Conservação)
Verifica a consistência física do modelo matemático por meio da decomposição das potências úteis, inercial e de perdas (efeito Joule e atritos mecânicos), comprovando que o erro de fechamento do balanço energético permanece na ordem de $10^{-12}\text{ W}$ (precisão de ponto flutuante).
![Análise Energética (Potências e Conservação)](imagens/analise_energetica_digital.png)

#### 🎯 Análise de Eficiência ($C_p$)
Exibe o comportamento dinâmico do Coeficiente de Potência ($C_p$) da turbina ao longo do ensaio, refletindo a eficiência de conversão aerodinâmica sob variação de vento e atuação do controle de passo.
![Análise de Eficiência](imagens/analise_eficiencia_cp_digital.png)

---

### 📄 Histórico Operacional e Transições
Conforme observado nos registros do sistema, o controlador detecta e reage aos eventos do modelo responsável por gerar a referência de torque do motor emulador de vento, e os eventos do Gêmeo Digital se aproximam com elevada precisão dos eventos reais da bancada (como o instante de acionamento do inversor/MPPT):

```text
=======================================================
=== HISTÓRICO DE EVENTOS DO SISTEMA (Vento 'Natural') ===
=======================================================
[1.643s] [HW] Coef. torque estático alterado para: False
[1.740s] [TWIN] Coef. torque estático alterado para: False
[8.048s] [MPPT] Inversor ligou (Tensão > 90V por 5.0s)
[8.048s] [TWIN] Flag vazio alterado para: False
=======================================================

=======================================================
=== HISTÓRICO DE EVENTOS DO SISTEMA (Vento Escada) ===
=======================================================
[11.004s] [HW] Coef. torque estático alterado para: False
[11.514s] [TWIN] Coef. torque estático alterado para: False
[20.000s] [TWIN] Coef. torque estático alterado para: True
[20.012s] [HW] Coef. torque estático alterado para: False
[20.069s] [TWIN] Coef. torque estático alterado para: False
[26.054s] [MPPT] Inversor ligou (Tensão > 90V por 5.0s)
[26.054s] [TWIN] Flag vazio alterado para: False
[86.405s] [MPPT] Inversor desligou! (Tensão caiu abaixo de 90V)
[86.405s] [TWIN] Flag vazio alterado para: True
=======================================================
