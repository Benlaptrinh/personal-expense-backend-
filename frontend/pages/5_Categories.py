import streamlit as st


def render() -> None:
    st.title("🏷️ Categories")
    st.write("CRUD UI for categories will interact with /v1/expenses/categories endpoints.")


if __name__ == "__main__":
    render()


