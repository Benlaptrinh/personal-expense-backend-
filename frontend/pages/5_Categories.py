import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

import httpx
import streamlit as st

from utils.api_client import api_delete, api_get, api_post, api_put
from utils.logger import FrontendLogger


def load_categories() -> list[dict]:
    """Load categories from backend API."""
    try:
        categories = api_get("/expenses/categories")
        FrontendLogger.info("Categories loaded successfully", {"count": len(categories)})
        return categories
    except Exception as exc:  # noqa: BLE001
        FrontendLogger.error("Failed to load categories", error=exc)
        st.error(f"Lỗi tải danh mục: {exc}")
        return []


def render() -> None:
    st.title("🏷️ Categories")
    FrontendLogger.info("Categories page loaded")

    # Load categories
    if "categories" not in st.session_state:
        st.session_state["categories"] = load_categories()

    categories = st.session_state["categories"]

    # Tabs for different operations
    tab1, tab2, tab3 = st.tabs(["📋 Danh sách", "➕ Thêm mới", "✏️ Chỉnh sửa"])

    with tab1:
        st.subheader("Danh sách Categories")
        
        if not categories:
            st.info("Chưa có category nào. Hãy thêm category mới ở tab 'Thêm mới'.")
        else:
            # Display categories in a table
            for idx, category in enumerate(categories):
                with st.container():
                    col1, col2, col3, col4 = st.columns([3, 1, 1, 1])
                    
                    with col1:
                        icon_display = category.get("icon") or "📁"
                        color = category.get("color") or "#000000"
                        st.markdown(
                            f"<h4 style='color: {color};'>{icon_display} {category['name']}</h4>",
                            unsafe_allow_html=True
                        )
                    
                    with col2:
                        st.text(f"ID: {category['id']}")
                    
                    with col3:
                        if category.get("icon"):
                            st.text(f"Icon: {category['icon']}")
                        if category.get("color"):
                            st.text(f"Color: {category['color']}")
                    
                    with col4:
                        if st.button("🗑️ Xóa", key=f"delete_{category['id']}"):
                            try:
                                api_delete(f"/expenses/categories/{category['id']}")
                                st.success(f"Đã xóa category '{category['name']}'")
                                # Reload categories
                                del st.session_state["categories"]
                                st.rerun()
                            except Exception as exc:  # noqa: BLE001
                                FrontendLogger.error("Failed to delete category", error=exc)
                                st.error(f"Lỗi khi xóa category: {exc}")
                    
                    if idx < len(categories) - 1:
                        st.divider()

    with tab2:
        st.subheader("Thêm Category mới")
        
        with st.form("create_category_form"):
            name = st.text_input("Tên category *", max_chars=50, help="Tên category (2-50 ký tự)")
            icon = st.text_input("Icon", max_chars=10, help="Emoji hoặc icon (tối đa 10 ký tự)")
            color = st.color_picker("Màu sắc", value="#000000", help="Màu hiển thị cho category")
            
            submitted = st.form_submit_button("Tạo mới", type="primary")
            
            if submitted:
                if not name or len(name.strip()) < 2:
                    st.error("Tên category phải có ít nhất 2 ký tự.")
                    FrontendLogger.warning("Form submission rejected - invalid name", {"name": name})
                else:
                    FrontendLogger.info("Form submitted - attempting to create category", {
                        "name": name,
                        "icon": icon,
                        "color": color,
                    })
                    try:
                        payload = {
                            "name": name.strip(),
                        }
                        if icon and icon.strip():
                            payload["icon"] = icon.strip()
                        if color and color != "#000000":
                            payload["color"] = color
                        
                        result = api_post("/expenses/categories", data=payload)
                        FrontendLogger.info("Category created successfully", {"category_id": result.get("id")})
                        st.success(f"Đã tạo category '{result['name']}' thành công!")
                        # Clear categories cache to force reload
                        if "categories" in st.session_state:
                            del st.session_state["categories"]
                        st.rerun()
                    except httpx.HTTPStatusError as exc:  # noqa: BLE001
                        FrontendLogger.error("Failed to create category", error=exc)
                        # Try to extract error message from response
                        try:
                            error_detail = exc.response.json()
                            if "detail" in error_detail:
                                error_message = error_detail["detail"]
                                if exc.response.status_code == 409:
                                    st.error(f"⚠️ {error_message}")
                                else:
                                    st.error(f"Lỗi: {error_message}")
                            else:
                                st.error(f"Lỗi khi tạo category: {exc}")
                        except Exception:
                            if exc.response.status_code == 409:
                                st.error("⚠️ Category với tên này đã tồn tại. Vui lòng chọn tên khác.")
                            elif exc.response.status_code == 422:
                                st.error("Lỗi xác thực dữ liệu. Vui lòng kiểm tra lại thông tin nhập.")
                            else:
                                st.error(f"Lỗi khi tạo category: {exc}")
                    except Exception as exc:  # noqa: BLE001
                        FrontendLogger.error("Failed to create category", error=exc)
                        error_msg = str(exc)
                        if "422" in error_msg or "validation" in error_msg.lower():
                            st.error("Lỗi xác thực dữ liệu. Vui lòng kiểm tra lại thông tin nhập.")
                        elif "409" in error_msg or "already exists" in error_msg.lower() or "duplicate" in error_msg.lower():
                            st.error("⚠️ Category với tên này đã tồn tại. Vui lòng chọn tên khác.")
                        else:
                            st.error(f"Lỗi khi tạo category: {exc}")

    with tab3:
        st.subheader("Chỉnh sửa Category")
        
        if not categories:
            st.info("Chưa có category nào để chỉnh sửa.")
        else:
            # Select category to edit
            category_options = {f"{c['name']} (ID: {c['id']})": c for c in categories}
            selected_label = st.selectbox("Chọn category để chỉnh sửa", list(category_options.keys()))
            
            if selected_label:
                selected_category = category_options[selected_label]
                
                with st.form("update_category_form"):
                    st.info(f"Đang chỉnh sửa: **{selected_category['name']}** (ID: {selected_category['id']})")
                    
                    name = st.text_input(
                        "Tên category *",
                        value=selected_category.get("name", ""),
                        max_chars=50,
                        help="Tên category (2-50 ký tự)"
                    )
                    icon = st.text_input(
                        "Icon",
                        value=selected_category.get("icon") or "",
                        max_chars=10,
                        help="Emoji hoặc icon (tối đa 10 ký tự)"
                    )
                    current_color = selected_category.get("color") or "#000000"
                    color = st.color_picker(
                        "Màu sắc",
                        value=current_color,
                        help="Màu hiển thị cho category"
                    )
                    
                    submitted = st.form_submit_button("Cập nhật", type="primary")
                    
                    if submitted:
                        if not name or len(name.strip()) < 2:
                            st.error("Tên category phải có ít nhất 2 ký tự.")
                            FrontendLogger.warning("Form submission rejected - invalid name", {"name": name})
                        else:
                            FrontendLogger.info("Form submitted - attempting to update category", {
                                "category_id": selected_category["id"],
                                "name": name,
                                "icon": icon,
                                "color": color,
                            })
                            try:
                                payload = {}
                                
                                # Only include fields that changed
                                if name.strip() != selected_category.get("name", ""):
                                    payload["name"] = name.strip()
                                
                                current_icon = selected_category.get("icon") or ""
                                new_icon = icon.strip() if icon.strip() else None
                                if new_icon != current_icon:
                                    payload["icon"] = new_icon
                                
                                current_color_val = selected_category.get("color") or "#000000"
                                if color != current_color_val:
                                    payload["color"] = color
                                
                                if payload:
                                    result = api_put(f"/expenses/categories/{selected_category['id']}", data=payload)
                                    FrontendLogger.info("Category updated successfully", {"category_id": result.get("id")})
                                    st.success(f"Đã cập nhật category '{result['name']}' thành công!")
                                    # Clear categories cache to force reload
                                    if "categories" in st.session_state:
                                        del st.session_state["categories"]
                                    st.rerun()
                                else:
                                    st.info("Không có thay đổi nào để cập nhật.")
                            except httpx.HTTPStatusError as exc:  # noqa: BLE001
                                FrontendLogger.error("Failed to update category", error=exc)
                                # Try to extract error message from response
                                try:
                                    error_detail = exc.response.json()
                                    if "detail" in error_detail:
                                        error_message = error_detail["detail"]
                                        if exc.response.status_code == 409:
                                            st.error(f"⚠️ {error_message}")
                                        elif exc.response.status_code == 404:
                                            st.error("Category không tồn tại.")
                                        else:
                                            st.error(f"Lỗi: {error_message}")
                                    else:
                                        st.error(f"Lỗi khi cập nhật category: {exc}")
                                except Exception:
                                    if exc.response.status_code == 409:
                                        st.error("⚠️ Category với tên này đã tồn tại. Vui lòng chọn tên khác.")
                                    elif exc.response.status_code == 404:
                                        st.error("Category không tồn tại.")
                                    elif exc.response.status_code == 422:
                                        st.error("Lỗi xác thực dữ liệu. Vui lòng kiểm tra lại thông tin nhập.")
                                    else:
                                        st.error(f"Lỗi khi cập nhật category: {exc}")
                            except Exception as exc:  # noqa: BLE001
                                FrontendLogger.error("Failed to update category", error=exc)
                                error_msg = str(exc)
                                if "404" in error_msg:
                                    st.error("Category không tồn tại.")
                                elif "422" in error_msg or "validation" in error_msg.lower():
                                    st.error("Lỗi xác thực dữ liệu. Vui lòng kiểm tra lại thông tin nhập.")
                                elif "409" in error_msg or "already exists" in error_msg.lower() or "duplicate" in error_msg.lower():
                                    st.error("⚠️ Category với tên này đã tồn tại. Vui lòng chọn tên khác.")
                                else:
                                    st.error(f"Lỗi khi cập nhật category: {exc}")


if __name__ == "__main__":
    render()
