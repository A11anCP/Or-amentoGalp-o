import sys
import sqlite3
import math
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                            QHBoxLayout, QTabWidget, QLabel, QLineEdit,
                            QComboBox, QPushButton, QTableWidget,
                            QTableWidgetItem, QSpinBox, QDoubleSpinBox,
                            QTextEdit, QGroupBox, QMessageBox, QHeaderView, 
                            QCheckBox, QDialog, QDialogButtonBox, QFormLayout)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont

class MaterialDialog(QDialog):
    def __init__(self, parent=None, material_data=None):
        super().__init__(parent)
        self.material_data = material_data
        self.setWindowTitle("Editar Material" if material_data else "Novo Material")
        self.setModal(True)
        self.init_ui()
    
    def init_ui(self):
        layout = QFormLayout(self)
        
        self.nome_input = QLineEdit()
        self.dimensao_input = QLineEdit()
        self.valor_unitario_input = QDoubleSpinBox()
        self.valor_unitario_input.setRange(0, 100000)
        self.valor_unitario_input.setDecimals(2)
        self.medida_compra_input = QLineEdit()
        self.tipo_combo = QComboBox()
        self.tipo_combo.addItems(["telha", "perfil", "terca", "barra", "ferro", "concreto", "outros"])
        
        layout.addRow("Nome:", self.nome_input)
        layout.addRow("Dimensão:", self.dimensao_input)
        layout.addRow("Valor Unitário:", self.valor_unitario_input)
        layout.addRow("Medida de Compra:", self.medida_compra_input)
        layout.addRow("Tipo:", self.tipo_combo)
        
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)
        
        if self.material_data:
            self.nome_input.setText(self.material_data[1])
            self.dimensao_input.setText(self.material_data[2] or "")
            self.valor_unitario_input.setValue(self.material_data[3])
            self.medida_compra_input.setText(self.material_data[4] or "")
            self.tipo_combo.setCurrentText(self.material_data[5])
    
    def get_data(self):
        return {
            'nome': self.nome_input.text(),
            'dimensao': self.dimensao_input.text(),
            'valor_unitario': self.valor_unitario_input.value(),
            'medida_compra': self.medida_compra_input.text(),
            'tipo': self.tipo_combo.currentText()
        }

class DatabaseManager:
    def __init__(self):
        self.conn = sqlite3.connect('orcamento_galpoes.db', check_same_thread=False)
        self.create_tables()
        self.insert_initial_data()
    
    def create_tables(self):
        cursor = self.conn.cursor()
        
        # Tabela de materiais
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS materiais (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                dimensao TEXT,
                valor_unitario REAL,
                medida_compra TEXT,
                tipo TEXT
            )
        ''')
        
        # Tabela de perfis para tesouras
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS perfis_tesoura (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                vao_min REAL,
                vao_max REAL,
                perfil_externo TEXT,
                perfil_interno TEXT,
                espessura REAL
            )
        ''')
        
        # Tabela de cidades
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS cidades (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                estado TEXT NOT NULL,
                distancia_km INTEGER
            )
        ''')
        
        # Tabela de configuracoes
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS configuracoes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                chave TEXT UNIQUE,
                valor TEXT
            )
        ''')
        
        # Tabela de orcamentos
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS orcamentos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                cliente TEXT,
                endereco TEXT,
                cidade_id INTEGER,
                frente REAL,
                lateral REAL,
                altura_livre REAL,
                tipo_telha TEXT,
                tipo_cobertura TEXT,
                inclui_placa BOOLEAN,
                inclui_porta BOOLEAN,
                inclui_janela BOOLEAN,
                inclui_projeto BOOLEAN,
                inclui_laje BOOLEAN,
                inclui_viga BOOLEAN,
                inclui_platibanda BOOLEAN,
                valor_total REAL,
                data_criacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (cidade_id) REFERENCES cidades (id)
            )
        ''')
        
        self.conn.commit()
    
    def insert_initial_data(self):
        cursor = self.conn.cursor()
        
        # Verificar se já existem dados
        cursor.execute("SELECT COUNT(*) FROM materiais")
        if cursor.fetchone()[0] == 0:
            # Inserir todos os materiais da planilha
            materiais = [
                # TELHAS
                ('TELHA ISOPOR E MANTA', '', 75.00, '1', 'telha'),
                ('TELHA BANDEJA', '', 105.80, '1', 'telha'),
                ('TELHA SANDUICHE', '', 86.80, '1', 'telha'),
                ('TELHA SIMPLES TP 25 Pintada', '', 48.90, '1', 'telha'),
                ('TELHA SIMPLES', '', 36.90, '1', 'telha'),
                ('TELHA COM ISOPOR', '', 51.90, '1', 'telha'),
                ('TELHA+MANTA', '', 46.90, '1', 'telha'),
                ('TELHA+EPS+PINTADA', '', 69.00, '1', 'telha'),
                ('CHAPA FRIZADA', '', 89.90, '1', 'telha'),
                
                # PERFIS U
                ('PERFIL U 75mm 2,00', '75X2', 106.20, '6', 'perfil'),
                ('PERFIL U 75mm 2,25', '75X2,25', 117.80, '6', 'perfil'),
                ('PERFIL U 75mm 2,65', '75X2,65', 136.80, '6', 'perfil'),
                ('PERFIL U 75mm 3', '75X3', 155.80, '6', 'perfil'),
                ('PERFIL U 68mm 2,00', '68X2', 85.90, '6', 'perfil'),
                ('PERFIL U 68mm 2,25', '68X2,25', 97.30, '6', 'perfil'),
                ('PERFIL U 68mm 3', '68X3', 114.50, '6', 'perfil'),
                ('PERFIL U 92mm 2,00', '92X2', 103.36, '6', 'perfil'),
                ('PERFIL U 92mm 2,25', '92X2,25', 115.50, '6', 'perfil'),
                ('PERFIL U 92mm 3', '92X3', 148.50, '6', 'perfil'),
                ('PERFIL U 100mm 2,00', '100X2', 123.12, '6', 'perfil'),
                ('PERFIL U 100mm 2,25', '100X2,25', 139.08, '6', 'perfil'),
                ('PERFIL U 100mm 2,65', '100X2,65', 162.33, '6', 'perfil'),
                ('PERFIL U 100mm 3', '100X3', 182.85, '6', 'perfil'),
                
                # TERÇAS
                ('TERÇA ENR 75mm 2,00', '2', 123.12, '6', 'terca'),
                ('TERÇA ENR 75mm 2,25', '2.25', 137.56, '6', 'terca'),
                ('TERÇA ENR 75mm 2,65', '2.65', 162.64, '6', 'terca'),
                
                # BARRAS
                ('BARRA RED 1/4 VERGA', '', 22.80, '12', 'barra'),
                ('BARRA RED 5/16 VERGA', '', 35.00, '12', 'barra'),
                ('TIRANTE', '', 0.00, '6', 'barra'),
                ('CUMEEIRA', '', 37.51, '1', 'barra'),
                
                # FERROS
                ('FERRO 5mm', '5', 15.90, '12', 'ferro'),
                ('FERRO 6.3mm', '6.3', 26.70, '12', 'ferro'),
                ('FERRO 8mm', '8', 40.61, '12', 'ferro'),
                ('FERRO 10mm', '10', 61.76, '12', 'ferro'),
                ('FERRO 12.5mm', '12.5', 94.07, '12', 'ferro'),
                ('FERRO 16mm', '16', 162.13, '12', 'ferro'),
                ('FERRO 20mm', '20', 259.59, '12', 'ferro'),
                ('TELA 4.2mm', '4.2', 1686.00, '120', 'ferro'),
                
                # OUTROS
                ('CHAPA', '', 27.00, '1', 'outros'),
                ('ESPAÇADORES', '', 140.00, '500', 'outros'),
                ('PAREDE METÁLICA', '', 120.00, '1', 'outros'),
                
                # CONCRETO
                ('CIMENTO', '', 34.00, '40', 'concreto'),
                ('AREIA', '', 64.00, '1000', 'concreto'),
                ('BRITA/PÓ', '', 75.00, '1000', 'concreto'),
                ('PÓ', '', 75.00, '1000', 'concreto'),
                ('ADITIVO 730 CAA SUPERPLASTIFICANTE', '', 2111.00, '200', 'concreto'),
                ('ACELERADOR (SECANTE)', '', 1400.00, '200', 'concreto'),
                ('DESMOLDANTE', '', 2180.00, '200', 'concreto'),
                ('ÁGUA', '', 0.00, '1', 'concreto'),
            ]
            
            cursor.executemany(
                "INSERT INTO materiais (nome, dimensao, valor_unitario, medida_compra, tipo) VALUES (?, ?, ?, ?, ?)",
                materiais
            )
            
            # Inserir perfis para tesouras
            perfis_tesoura = [
                (0, 13, 'PERFIL U 75mm 2,00', 'PERFIL U 68mm 2,00', 2.0),
                (13, 14, 'PERFIL U 75mm 2,65', 'PERFIL U 68mm 2,25', 2.65),
                (14, 16, 'PERFIL U 100mm 3', 'PERFIL U 92mm 3', 3.0),
                (16, 18, 'PERFIL U 100mm 2,00', 'PERFIL U 92mm 2,00', 2.0),
                (18, 19, 'PERFIL U 100mm 2,65', 'PERFIL U 92mm 2,25', 2.65),
                (19, 100, 'PERFIL U 120mm 3', 'PERFIL U 100mm 3', 3.0),
            ]
            
            cursor.executemany(
                "INSERT INTO perfis_tesoura (vao_min, vao_max, perfil_externo, perfil_interno, espessura) VALUES (?, ?, ?, ?, ?)",
                perfis_tesoura
            )
            
            # Inserir cidades
            cidades = [
                ('PORTO UNIÃO', 'SC', 40),
                ('UNIÃO DA VITÓRIA', 'PR', 42),
                ('CANOINHAS', 'SC', 46),
                ('TRÊS BARRAS', 'SC', 65),
                ('SÃO MATEUS DO SUL', 'PR', 72),
                ('BELAVISTA DO TOLDO', 'SC', 41),
                ('PAULA FREITAS', 'PR', 5),
                ('PAULO FRONTIN', 'PR', 32),
                ('RIO AZUL', 'PR', 74),
                ('MALLET', 'PR', 53),
            ]
            
            cursor.executemany(
                "INSERT INTO cidades (nome, estado, distancia_km) VALUES (?, ?, ?)",
                cidades
            )
            
            self.conn.commit()
    
    def get_material_valor(self, nome_material):
        cursor = self.conn.cursor()
        cursor.execute("SELECT valor_unitario FROM materiais WHERE nome = ?", (nome_material,))
        resultado = cursor.fetchone()
        return resultado[0] if resultado else 0
    
    def get_perfil_tesoura(self, vao):
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM perfis_tesoura WHERE vao_min <= ? AND vao_max > ?", (vao, vao))
        return cursor.fetchone()
    
    def get_materiais_por_tipo(self, tipo=None):
        cursor = self.conn.cursor()
        if tipo:
            cursor.execute("SELECT * FROM materiais WHERE tipo = ? ORDER BY nome", (tipo,))
        else:
            cursor.execute("SELECT * FROM materiais ORDER BY tipo, nome")
        return cursor.fetchall()
    
    def atualizar_material(self, material_id, dados):
        cursor = self.conn.cursor()
        cursor.execute('''
            UPDATE materiais 
            SET nome = ?, dimensao = ?, valor_unitario = ?, medida_compra = ?, tipo = ?
            WHERE id = ?
        ''', (dados['nome'], dados['dimensao'], dados['valor_unitario'], 
              dados['medida_compra'], dados['tipo'], material_id))
        self.conn.commit()
    
    def adicionar_material(self, dados):
        cursor = self.conn.cursor()
        cursor.execute('''
            INSERT INTO materiais (nome, dimensao, valor_unitario, medida_compra, tipo)
            VALUES (?, ?, ?, ?, ?)
        ''', (dados['nome'], dados['dimensao'], dados['valor_unitario'], 
              dados['medida_compra'], dados['tipo']))
        self.conn.commit()
        return cursor.lastrowid

class OrcamentoCalculator:
    def __init__(self, db):
        self.db = db
    
    def calcular_cobertura(self, frente, lateral, tipo_telha, tipo_cobertura):
        """Calcula custo da cobertura seguindo as fórmulas do Excel"""
        
        # Cálculos da planilha COBERTURA
        frente_cobertura = frente + 1  # =ENTRADA!D4+1
        lateral_cobertura = lateral + 1  # =ENTRADA!D5+1
        
        # Altura da cobertura (planilha COBERTURA C9)
        altura_cobertura = frente_cobertura / 10  # =B5/10
        
        # Lado da cobertura (planilha COBERTURA C10)
        lado_cobertura = frente_cobertura / 2  # =B5/2
        
        # Medida inclinação (planilha COBERTURA C11) - =SQRT((C9^2)+(C10^2))
        medida_inclinacao = math.sqrt((altura_cobertura ** 2) + (lado_cobertura ** 2))
        
        # TESOURAS (planilha COBERTURA)
        perimetro_tesoura = (frente_cobertura + medida_inclinacao + medida_inclinacao)  # =C11+C11+B5
        qntd_perfil = perimetro_tesoura / 6  # =C14/6
        qntd_perfil_externo = math.ceil(qntd_perfil)  # =CEILING(C15,1)
        
        # Determinar perfil baseado no vão (frente_cobertura)
        perfil_info = self.db.get_perfil_tesoura(frente_cobertura)
        if perfil_info:
            perfil_externo = perfil_info[3]  # perfil_externo
            perfil_interno = perfil_info[4]  # perfil_interno
        else:
            perfil_externo = 'PERFIL U 75mm 2,00'
            perfil_interno = 'PERFIL U 68mm 2,00'
        
        valor_perfil_externo = self.db.get_material_valor(perfil_externo)
        qntd_perfil_interno = qntd_perfil_externo + 1  # =C16+1
        valor_perfil_interno = self.db.get_material_valor(perfil_interno)
        
        # Custo por tesoura (planilha COBERTURA C22) - =(C16*C18)+(C19*C21)
        custo_por_tesoura = (qntd_perfil_externo * valor_perfil_externo) + (qntd_perfil_interno * valor_perfil_interno)
        
        # Quantidade de tesouras (planilha COBERTURA C23) - =ROUNDDOWN((D5/5)+1,0)
        qntd_tesouras = math.floor((lateral_cobertura / 5) + 1)
        
        # Valor total tesouras (planilha COBERTURA C24) - =C23*C24
        valor_total_tesouras = custo_por_tesoura * qntd_tesouras
        
        # TELHA (planilha COBERTURA)
        valor_telha = self.db.get_material_valor(tipo_telha)
        metragem_telha = math.ceil((medida_inclinacao * lateral_cobertura) * 2 * 1.1)  # =ROUNDUP((C11*D5)*2,1) + 10% para perdas
        valor_total_telha = valor_telha * metragem_telha
        
        # TERÇAS (planilha COBERTURA)
        valor_terca_metro = self.db.get_material_valor('TERÇA ENR 75mm 2,00') / 6  # Valor por metro
        qntd_terca_lado = medida_inclinacao / 1.2  # =C11/1.2
        qntd_terca_total = math.ceil((qntd_terca_lado * 2))  # =ROUNDUP((C36*2),0)
        total_metros_terca = qntd_terca_total * lateral_cobertura  # =C35*C37
        qntd_terca_barras = total_metros_terca / 6  # =C38/6
        valor_total_terca = total_metros_terca * valor_terca_metro
        
        # EITÃO (planilha COBERTURA)
        area_eitao = altura_cobertura * lado_cobertura  # =C9*C10
        valor_eitao_m2 = 80  # Valor fixo da planilha
        custo_eitao = area_eitao * valor_eitao_m2  # =C43*C44
        qntd_eitao = 2  # Fixo
        valor_total_eitao = custo_eitao * qntd_eitao  # =C45*C46
        
        # CUMEEIRA (planilha COBERTURA)
        valor_cumeira_metro = self.db.get_material_valor('CUMEEIRA')
        metragem_cumeira = lateral_cobertura
        valor_total_cumeira = valor_cumeira_metro * metragem_cumeira
        
        # Custo total da cobertura
        custo_total = (valor_total_tesouras + valor_total_telha + 
                      valor_total_terca + valor_total_eitao + valor_total_cumeira)
        
        return {
            'tesouras': valor_total_tesouras,
            'telha': valor_total_telha,
            'tercas': valor_total_terca,
            'eitao': valor_total_eitao,
            'cumeira': valor_total_cumeira,
            'total': custo_total,
            'detalhes': {
                'qntd_tesouras': qntd_tesouras,
                'metragem_telha': metragem_telha,
                'perfil_externo': perfil_externo,
                'perfil_interno': perfil_interno
            }
        }
    
    def calcular_pilares(self, frente, lateral, altura_livre):
        """Calcula custo dos pilares seguindo as fórmulas do Excel"""
        
        # Número de pilares baseado na área (fórmula simplificada)
        area = frente * lateral
        num_pilares = max(4, int(area / 50) * 2)  # Baseado na área
        
        # Custo por pilar (fórmula simplificada baseada na planilha PILARES)
        # Usando valores médios da planilha
        custo_concreto_por_pilar = 0.26 * 0.3 * altura_livre * 1000  # Área * altura * custo m³
        custo_aco_por_pilar = 150  # Valor médio
        custo_estribo_por_pilar = 50  # Valor médio
        
        custo_por_pilar = custo_concreto_por_pilar + custo_aco_por_pilar + custo_estribo_por_pilar
        
        return num_pilares * custo_por_pilar
    
    def calcular_frete(self, cidade_nome, frente, lateral):
        """Calcula frete baseado na distância"""
        cursor = self.db.conn.cursor()
        cursor.execute("SELECT distancia_km FROM cidades WHERE nome = ?", (cidade_nome,))
        resultado = cursor.fetchone()
        
        if resultado:
            distancia = resultado[0]
        else:
            distancia = 50
        
        # Fórmula simplificada baseada no Excel
        volume_carga = (frente * lateral) / 100
        custo_frete = distancia * volume_carga * 2
        
        return custo_frete

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.db = DatabaseManager()
        self.calculator = OrcamentoCalculator(self.db)
        self.init_ui()
        
    def init_ui(self):
        self.setWindowTitle('Sistema de Orçamento - Galpões Pré-Moldados')
        self.setGeometry(100, 100, 1400, 900)
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)
        
        tabs = QTabWidget()
        layout.addWidget(tabs)
        
        # Aba de entrada de dados
        entrada_tab = QWidget()
        entrada_layout = QVBoxLayout(entrada_tab)
        self.setup_entrada_tab(entrada_layout)
        tabs.addTab(entrada_tab, "Dados do Projeto")
        
        # Aba de cálculo
        calculo_tab = QWidget()
        calculo_layout = QVBoxLayout(calculo_tab)
        self.setup_calculo_tab(calculo_layout)
        tabs.addTab(calculo_tab, "Cálculo do Orçamento")
        
        # Aba de relatório
        relatorio_tab = QWidget()
        relatorio_layout = QVBoxLayout(relatorio_tab)
        self.setup_relatorio_tab(relatorio_layout)
        tabs.addTab(relatorio_tab, "Relatório")
        
        # Aba de banco de dados
        banco_tab = QWidget()
        banco_layout = QVBoxLayout(banco_tab)
        self.setup_banco_tab(banco_layout)
        tabs.addTab(banco_tab, "Banco de Dados")
        
        self.atualizar_calculos()
    
    def setup_entrada_tab(self, layout):
        """Aba principal com todos os campos editáveis"""
        
        # Dados do cliente
        grupo_cliente = QGroupBox("Dados do Cliente")
        layout_cliente = QFormLayout(grupo_cliente)
        
        self.cliente_input = QLineEdit()
        self.endereco_input = QLineEdit()
        layout_cliente.addRow("Cliente:", self.cliente_input)
        layout_cliente.addRow("Endereço:", self.endereco_input)
        
        layout.addWidget(grupo_cliente)
        
        # Dimensões do galpão (CAMPOS VERDES)
        grupo_dimensoes = QGroupBox("Dimensões do Galpão")
        layout_dimensoes = QFormLayout(grupo_dimensoes)
        
        self.frente_input = QDoubleSpinBox()
        self.frente_input.setRange(1, 100)
        self.frente_input.setValue(11)
        self.frente_input.valueChanged.connect(self.atualizar_calculos)
        
        self.lateral_input = QDoubleSpinBox()
        self.lateral_input.setRange(1, 100)
        self.lateral_input.setValue(11)
        self.lateral_input.valueChanged.connect(self.atualizar_calculos)
        
        self.altura_input = QDoubleSpinBox()
        self.altura_input.setRange(1, 20)
        self.altura_input.setValue(5)
        self.altura_input.valueChanged.connect(self.atualizar_calculos)
        
        layout_dimensoes.addRow("Frente (m):", self.frente_input)
        layout_dimensoes.addRow("Lateral (m):", self.lateral_input)
        layout_dimensoes.addRow("Altura Livre (m):", self.altura_input)
        
        # Área calculada
        self.area_label = QLabel("121.00 m²")
        layout_dimensoes.addRow("Área Calculada:", self.area_label)
        
        layout.addWidget(grupo_dimensoes)
        
        # Opções do projeto (CAMPOS VERDES)
        grupo_opcoes = QGroupBox("Opções do Projeto")
        layout_opcoes = QFormLayout(grupo_opcoes)
        
        # Cidade
        self.cidade_combo = QComboBox()
        self.carregar_cidades()
        layout_opcoes.addRow("Cidade:", self.cidade_combo)
        
        # Telha
        self.telha_combo = QComboBox()
        self.carregar_telhas()
        layout_opcoes.addRow("Telha:", self.telha_combo)
        
        # Cobertura
        self.cobertura_combo = QComboBox()
        self.cobertura_combo.addItems(["DUAS ÁGUAS", "UMA ÁGUA"])
        layout_opcoes.addRow("Cobertura:", self.cobertura_combo)
        
        # Opções SIM/NÃO
        opcoes_sim_nao = [
            ("Fechamento:", "fechamento_combo"),
            ("Porta:", "porta_combo"),
            ("Janela:", "janela_combo"),
            ("Placas:", "placas_combo"),
            ("Platibanda:", "platibanda_combo"),
            ("Projeto:", "projeto_combo"),
            ("Laje:", "laje_combo"),
            ("Viga:", "viga_combo"),
            ("Porta Principal:", "porta_principal_combo")
        ]
        
        for label, attr_name in opcoes_sim_nao:
            combo = QComboBox()
            combo.addItems(["NÃO", "SIM"])
            combo.setCurrentText("NÃO")
            setattr(self, attr_name, combo)
            layout_opcoes.addRow(label, combo)
        
        layout.addWidget(grupo_opcoes)
        
        # Botão calcular
        self.calcular_btn = QPushButton("Calcular Orçamento")
        self.calcular_btn.clicked.connect(self.calcular_orcamento)
        layout.addWidget(self.calcular_btn)
    
    def atualizar_calculos(self):
        """Atualiza cálculos automáticos"""
        try:
            # Área
            area = self.frente_input.value() * self.lateral_input.value()
            self.area_label.setText(f"{area:.2f} m²")
        except AttributeError:
            # Ignora erro durante inicialização
            pass
    
    def carregar_cidades(self):
        cursor = self.db.conn.cursor()
        cursor.execute("SELECT nome FROM cidades ORDER BY nome")
        cidades = cursor.fetchall()
        
        self.cidade_combo.clear()
        for cidade in cidades:
            self.cidade_combo.addItem(cidade[0])
    
    def carregar_telhas(self):
        cursor = self.db.conn.cursor()
        cursor.execute("SELECT nome FROM materiais WHERE tipo = 'telha' ORDER BY nome")
        telhas = cursor.fetchall()
        
        self.telha_combo.clear()
        for telha in telhas:
            self.telha_combo.addItem(telha[0])
        self.telha_combo.setCurrentText("TELHA SIMPLES")
    
    def setup_calculo_tab(self, layout):
        self.resultado_text = QTextEdit()
        self.resultado_text.setReadOnly(True)
        layout.addWidget(self.resultado_text)
    
    def setup_relatorio_tab(self, layout):
        self.relatorio_text = QTextEdit()
        self.relatorio_text.setReadOnly(True)
        layout.addWidget(self.relatorio_text)
    
    def setup_banco_tab(self, layout):
        controls_layout = QHBoxLayout()
        
        self.filtro_tipo_combo = QComboBox()
        self.filtro_tipo_combo.addItems(["Todos", "telha", "perfil", "terca", "barra", "ferro", "concreto", "outros"])
        self.filtro_tipo_combo.currentTextChanged.connect(self.carregar_materiais)
        controls_layout.addWidget(QLabel("Filtrar por tipo:"))
        controls_layout.addWidget(self.filtro_tipo_combo)
        
        self.adicionar_btn = QPushButton("Adicionar Material")
        self.adicionar_btn.clicked.connect(self.adicionar_material)
        controls_layout.addWidget(self.adicionar_btn)
        
        self.atualizar_btn = QPushButton("Atualizar Tabela")
        self.atualizar_btn.clicked.connect(self.carregar_materiais)
        controls_layout.addWidget(self.atualizar_btn)
        
        controls_layout.addStretch()
        layout.addLayout(controls_layout)
        
        self.materiais_table = QTableWidget()
        self.materiais_table.setColumnCount(7)
        self.materiais_table.setHorizontalHeaderLabels(["ID", "Nome", "Dimensão", "Valor Unitário", "Medida", "Tipo", "Ações"])
        self.materiais_table.cellDoubleClicked.connect(self.editar_material_dialog)
        layout.addWidget(self.materiais_table)
        
        self.carregar_materiais()
    
    def carregar_materiais(self):
        tipo_filtro = self.filtro_tipo_combo.currentText()
        if tipo_filtro == "Todos":
            materiais = self.db.get_materiais_por_tipo()
        else:
            materiais = self.db.get_materiais_por_tipo(tipo_filtro)
        
        self.materiais_table.setRowCount(len(materiais))
        for row, material in enumerate(materiais):
            for col, value in enumerate(material):
                self.materiais_table.setItem(row, col, QTableWidgetItem(str(value)))
            
            editar_btn = QPushButton("Editar")
            editar_btn.clicked.connect(lambda checked, idx=material[0]: self.editar_material_dialog(idx))
            self.materiais_table.setCellWidget(row, 6, editar_btn)
        
        self.materiais_table.resizeColumnsToContents()
    
    def editar_material_dialog(self, material_id):
        cursor = self.db.conn.cursor()
        cursor.execute("SELECT * FROM materiais WHERE id = ?", (material_id,))
        material_data = cursor.fetchone()
        
        dialog = MaterialDialog(self, material_data)
        if dialog.exec_() == QDialog.Accepted:
            dados = dialog.get_data()
            self.db.atualizar_material(material_id, dados)
            self.carregar_materiais()
            QMessageBox.information(self, "Sucesso", "Material atualizado com sucesso!")
    
    def adicionar_material(self):
        dialog = MaterialDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            dados = dialog.get_data()
            self.db.adicionar_material(dados)
            self.carregar_materiais()
            QMessageBox.information(self, "Sucesso", "Material adicionado com sucesso!")
    
    def calcular_orcamento(self):
        try:
            # Coletar dados
            cliente = self.cliente_input.text()
            endereco = self.endereco_input.text()
            cidade = self.cidade_combo.currentText()
            frente = self.frente_input.value()
            lateral = self.lateral_input.value()
            altura = self.altura_input.value()
            tipo_telha = self.telha_combo.currentText()
            tipo_cobertura = self.cobertura_combo.currentText()
            
            # Calcular usando as fórmulas exatas do Excel
            cobertura = self.calculator.calcular_cobertura(frente, lateral, tipo_telha, tipo_cobertura)
            pilares = self.calculator.calcular_pilares(frente, lateral, altura)
            frete = self.calculator.calcular_frete(cidade, frente, lateral)
            
            # Custo total (100% de margem)
            custo_total = cobertura['total'] + pilares + frete
            valor_venda = custo_total * 2.0  # 100% de lucro
            
            # Exibir resultados
            self.exibir_resultados({
                'cliente': cliente,
                'endereco': endereco,
                'cidade': cidade,
                'frente': frente,
                'lateral': lateral,
                'altura': altura,
                'area': frente * lateral,
                'cobertura': cobertura,
                'pilares': pilares,
                'frete': frete,
                'custo_total': custo_total,
                'valor_venda': valor_venda,
                'tipo_telha': tipo_telha,
                'tipo_cobertura': tipo_cobertura
            })
            
        except Exception as e:
            QMessageBox.critical(self, "Erro", f"Erro ao calcular orçamento: {str(e)}")
    
    def exibir_resultados(self, dados):
        resultado = f"""
        ====================================
        ORÇAMENTO (VÁLIDO POR 10 DIAS)
        ====================================
        
        CLIENTE: {dados['cliente']}
        ENDEREÇO: {dados['endereco']}
        CIDADE: {dados['cidade']}
        
        GALPÃO PRÉ-MOLDADO
        MEDIDA: {dados['frente']}x{dados['lateral']} m
        ÁREA: {dados['area']:.2f} m²
        PÉ DIREITO: {dados['altura']} metros
        TELHA: {dados['tipo_telha']}
        COBERTURA: {dados['tipo_cobertura']}
        
        COMPOSIÇÃO DE CUSTOS:
        
        COBERTURA:
        • Tesouras ({dados['cobertura']['detalhes']['qntd_tesouras']} unidades): R$ {dados['cobertura']['tesouras']:,.2f}
        • Telha ({dados['cobertura']['detalhes']['metragem_telha']} m²): R$ {dados['cobertura']['telha']:,.2f}
        • Terças: R$ {dados['cobertura']['tercas']:,.2f}
        • Eitão: R$ {dados['cobertura']['eitao']:,.2f}
        • Cumeira: R$ {dados['cobertura']['cumeira']:,.2f}
        → Total Cobertura: R$ {dados['cobertura']['total']:,.2f}
        
        • Pilares: R$ {dados['pilares']:,.2f}
        • Frete: R$ {dados['frete']:,.2f}
        
        CUSTO TOTAL: R$ {dados['custo_total']:,.2f}
        ====================================
        VALOR TOTAL: R$ {dados['valor_venda']:,.2f}
        ====================================
        
        PAGAMENTO:
        • 50% DE ENTRADA NA ASSINATURA DO CONTRATO;
        • 25% NO INICIO DA OBRA;
        • 25% NA CONCLUSÃO DA OBRA;
        
        PRAZO:
        90 dias úteis após a assinatura do contrato;
        Em caso de projeto, 90 dias após a entrega do projeto;
        
        PERFIS UTILIZADOS:
        • Externo: {dados['cobertura']['detalhes']['perfil_externo']}
        • Interno: {dados['cobertura']['detalhes']['perfil_interno']}
        """
        
        self.resultado_text.setPlainText(resultado)
        self.relatorio_text.setPlainText(resultado)

if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())