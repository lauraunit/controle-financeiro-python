import json
import os
from datetime import datetime
from typing import List, Dict

DATA_FILE = os.path.join("data", "gastos.json")


def garantir_estrutura() -> None:
    os.makedirs("data", exist_ok=True)


def carregar_gastos() -> List[Dict]:
    garantir_estrutura()

    if not os.path.exists(DATA_FILE):
        return []

    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            dados = json.load(f)
            return dados if isinstance(dados, list) else []
    except (json.JSONDecodeError, OSError):
        return []


def salvar_gastos(gastos: List[Dict]) -> None:
    garantir_estrutura()
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(gastos, f, ensure_ascii=False, indent=2)


def validar_data(data_str: str) -> bool:
    try:
        datetime.strptime(data_str, "%d/%m/%Y")
        return True
    except ValueError:
        return False


def ler_float_nao_negativo(mensagem: str) -> float:
    while True:
        entrada = input(mensagem).strip().replace(",", ".")
        try:
            valor = float(entrada)
            if valor < 0:
                print("❌ O valor não pode ser negativo.")
                continue
            return valor
        except ValueError:
            print("❌ Digite um número válido. Ex: 12.50")


def ler_data_valida(mensagem: str) -> str:
    while True:
        data_str = input(mensagem).strip()
        if validar_data(data_str):
            return data_str
        print("❌ Data inválida. Use dd/mm/aaaa (ex: 05/02/2026).")


def gerar_proximo_id(gastos: List[Dict]) -> int:
    if not gastos:
        return 1
    return max(g["id"] for g in gastos) + 1


def extrair_mes_ano(data_str: str) -> str:
    dt = datetime.strptime(data_str, "%d/%m/%Y")
    return dt.strftime("%m/%Y")


def adicionar_gasto(gastos: List[Dict]) -> None:
    print("\n=== Adicionar gasto ===")
    descricao = input("Descrição: ").strip()
    while not descricao:
        print("❌ A descrição não pode ser vazia.")
        descricao = input("Descrição: ").strip()

    categoria = input("Categoria: ").strip()
    while not categoria:
        print("❌ A categoria não pode ser vazia.")
        categoria = input("Categoria: ").strip()

    valor = ler_float_nao_negativo("Valor (ex: 12.50): ")
    data = ler_data_valida("Data (dd/mm/aaaa): ")

    novo = {
        "id": gerar_proximo_id(gastos),
        "descricao": descricao,
        "categoria": categoria,
        "valor": valor,
        "data": data
    }

    gastos.append(novo)
    salvar_gastos(gastos)
    print(f"✅ Gasto adicionado com ID {novo['id']}.")


def listar_gastos(gastos: List[Dict]) -> None:
    print("\n=== Listar gastos ===")
    if not gastos:
        print("Nenhum gasto cadastrado.")
        return

    gastos_ordenados = sorted(
        gastos,
        key=lambda g: datetime.strptime(g["data"], "%d/%m/%Y")
    )

    for g in gastos_ordenados:
        print(f"[ID {g['id']}] {g['data']} | {g['categoria']} | R$ {g['valor']:.2f} | {g['descricao']}")


def total_por_mes(gastos: List[Dict]) -> None:
    print("\n=== Total por mês ===")
    if not gastos:
        print("Nenhum gasto cadastrado.")
        return

    totais = {}
    for g in gastos:
        mes_ano = extrair_mes_ano(g["data"])
        totais[mes_ano] = totais.get(mes_ano, 0) + g["valor"]

    def chave_mes(mes_ano_str: str):
        return datetime.strptime("01/" + mes_ano_str, "%d/%m/%Y")

    for mes_ano in sorted(totais.keys(), key=chave_mes):
        print(f"{mes_ano}: R$ {totais[mes_ano]:.2f}")


def total_por_categoria(gastos: List[Dict]) -> None:
    print("\n=== Total por categoria ===")
    if not gastos:
        print("Nenhum gasto cadastrado.")
        return

    totais = {}
    for g in gastos:
        cat = g["categoria"].strip().lower()
        totais[cat] = totais.get(cat, 0) + g["valor"]

    for cat, total in sorted(totais.items(), key=lambda item: item[1], reverse=True):
        print(f"{cat.title()}: R$ {total:.2f}")


def remover_gasto(gastos: List[Dict]) -> None:
    print("\n=== Remover gasto ===")
    if not gastos:
        print("Nenhum gasto para remover.")
        return

    entrada = input("Digite o ID do gasto que deseja remover: ").strip()
    if not entrada.isdigit():
        print("❌ ID inválido (use um número inteiro).")
        return

    gasto_id = int(entrada)

    indice = next((i for i, g in enumerate(gastos) if g["id"] == gasto_id), None)
    if indice is None:
        print("❌ Não encontrei nenhum gasto com esse ID.")
        return

    removido = gastos.pop(indice)
    salvar_gastos(gastos)
    print(f"✅ Removido: [ID {removido['id']}] {removido['descricao']} (R$ {removido['valor']:.2f})")


def exibir_menu() -> None:
    print("\n==============================")
    print(" Controle Financeiro (Terminal)")
    print("==============================")
    print("1) Adicionar gasto")
    print("2) Listar gastos")
    print("3) Total por mês")
    print("4) Total por categoria")
    print("5) Remover gasto")
    print("0) Sair")


def main() -> None:
    gastos = carregar_gastos()

    while True:
        exibir_menu()
        opcao = input("Escolha uma opção: ").strip()

        if opcao == "1":
            adicionar_gasto(gastos)
        elif opcao == "2":
            listar_gastos(gastos)
        elif opcao == "3":
            total_por_mes(gastos)
        elif opcao == "4":
            total_por_categoria(gastos)
        elif opcao == "5":
            remover_gasto(gastos)
        elif opcao == "0":
            print("Até mais! 👋")
            break
        else:
            print("❌ Opção inválida. Tente novamente.")


if __name__ == "__main__":
    main()