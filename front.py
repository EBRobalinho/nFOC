import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

# Nome do arquivo Excel que já existe no diretório
EXCEL_FILE = "position.xlsx"

# Função para carregar todas as planilhas do arquivo Excel
def load_excel_sheets(file_path):
    try:
        # Carregar todas as planilhas do Excel em um dicionário
        sheets = pd.read_excel(file_path, sheet_name=None)
        return sheets
    except FileNotFoundError:
        st.error(f"Arquivo '{file_path}' não encontrado no diretório.")
        return {}

# Configuração da página
st.title("Visualização Gráfica do Arquivo Excel")

# Carregar todas as planilhas do arquivo Excel
st.write(f"Carregando o arquivo Excel: **{EXCEL_FILE}**")
sheets = load_excel_sheets(EXCEL_FILE)

# Verificar se o arquivo tem planilhas
if sheets:
    # Exibir os dados das planilhas
    st.subheader("Dados das Planilhas:")
    st.write("Planilha1: Vértices de uma seção")
    st.write("Planilha2: Pontos a serem plotados")
    
    try:
        # Carregar as planilhas
        planilha1 = sheets["Planilha1"]
        planilha2 = sheets["Planilha2"]

        # Mostrar os dados no Streamlit
        st.write("**Planilha1 - Vértices da Seção:**")
        st.dataframe(planilha1)

        st.write("**Planilha2 - Pontos a serem Plotados:**")
        st.dataframe(planilha2)

        # Plotar o gráfico
        st.subheader("Gráfico das Seções e Pontos:")
        fig, ax = plt.subplots(figsize=(8, 6))

        # Plotar a seção (Planilha1)
        ax.plot(planilha1["X"], planilha1["Y"], marker="o", label="Seção (Planilha1)")

        # Plotar os pontos (Planilha2)
        ax.scatter(planilha2["X"], planilha2["Y"], color="red", label="Pontos (Planilha2)")

        # Configurações do gráfico
        ax.set_title("Seção e Pontos Plotados")
        ax.set_xlabel("X (metros)")
        ax.set_ylabel("Y (metros)")
        ax.legend()
        ax.grid(True)

        # Mostrar o gráfico no Streamlit
        st.pyplot(fig)

    except KeyError as e:
        st.error(f"A planilha '{e.args[0]}' não foi encontrada no arquivo Excel.")
else:
    st.warning("O arquivo Excel está vazio ou não foi encontrado.")


#Fazer páginas separadas para cada funcionalidade:

#Verificação nFOC

#1. Edição dos dados do arquivo Excel
#2. Visualização Gráfica do Arquivo Excel
#3. Implementação das proprieades da seção
#4. Exposição dos dados