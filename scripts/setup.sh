#!/bin/bash

# 事件融合服务环境设置脚本

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 打印函数
print_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# 检查命令是否存在
check_command() {
    if ! command -v $1 &> /dev/null; then
        print_error "$1 命令未找到，请安装 $1"
        return 1
    fi
    return 0
}

# 检查必要的工具
check_prerequisites() {
    print_info "检查必要的工具..."
    
    local missing_tools=()
    
    if ! check_command "docker"; then
        missing_tools+=("docker")
    fi
    
    if ! check_command "docker-compose"; then
        missing_tools+=("docker-compose")
    fi
    
    if ! check_command "python3"; then
        missing_tools+=("python3")
    fi
    
    if ! check_command "pip3"; then
        missing_tools+=("pip3")
    fi
    
    if [ ${#missing_tools[@]} -ne 0 ]; then
        print_error "缺少必要工具: ${missing_tools[*]}"
        print_info "请安装缺少的工具后重新运行此脚本"
        exit 1
    fi
    
    print_success "所有必要工具已安装"
}

# 安装Python依赖
install_python_deps() {
    print_info "安装Python测试依赖..."
    
    # 创建虚拟环境（可选）
    if [ "$1" = "--venv" ]; then
        print_info "创建Python虚拟环境..."
        python3 -m venv venv
        source venv/bin/activate
        print_success "Python虚拟环境已创建并激活"
    fi
    
    # 安装测试依赖
    pip3 install requests statistics concurrent.futures
    
    print_success "Python依赖安装完成"
}

# 构建Docker镜像
build_images() {
    print_info "构建Docker镜像..."
    
    # 进入项目根目录
    cd "$(dirname "$0")/.."
    
    # 构建事件融合服务镜像
    print_info "构建事件融合服务镜像..."
    docker build -t event-fusion-service:latest ./services/event-fusion-service/
    
    # 构建视频服务镜像
    print_info "构建视频服务镜像..."
    docker build -t video-service:latest ./services/video-service/
    
    # 构建事件接收服务镜像
    print_info "构建事件接收服务镜像..."
    docker build -t event-receiver:latest ./services/event-receiver/
    
    print_success "所有Docker镜像构建完成"
}

# 启动服务
start_services() {
    print_info "启动服务..."
    
    cd "$(dirname "$0")/.."
    
    # 启动Docker Compose服务
    docker-compose -f docker/docker-compose.yml up -d
    
    print_info "等待服务启动..."
    sleep 30
    
    # 检查服务健康状态
    check_services_health
}

# 检查服务健康状态
check_services_health() {
    print_info "检查服务健康状态..."
    
    local services=(
        "http://localhost:8000/health|事件融合服务"
        "http://localhost:8001/health|视频生成服务"
        "http://localhost:8002/health|事件接收服务"
    )
    
    for service in "${services[@]}"; do
        IFS='|' read -ra SERVICE_INFO <<< "$service"
        local url="${SERVICE_INFO[0]}"
        local name="${SERVICE_INFO[1]}"
        
        local retries=10
        local success=false
        
        for ((i=1; i<=retries; i++)); do
            if curl -s -f "$url" > /dev/null 2>&1; then
                print_success "$name 健康检查通过"
                success=true
                break
            fi
            
            print_warning "$name 健康检查失败，重试 $i/$retries..."
            sleep 5
        done
        
        if [ "$success" = false ]; then
            print_error "$name 健康检查失败，服务可能未正常启动"
            return 1
        fi
    done
    
    print_success "所有服务健康检查通过"
}

# 停止服务
stop_services() {
    print_info "停止服务..."
    
    cd "$(dirname "$0")/.."
    docker-compose -f docker/docker-compose.yml down
    
    print_success "服务已停止"
}

# 清理环境
clean_environment() {
    print_info "清理环境..."
    
    cd "$(dirname "$0")/.."
    
    # 停止并删除容器
    docker-compose -f docker/docker-compose.yml down -v
    
    # 删除镜像（可选）
    if [ "$1" = "--images" ]; then
        print_info "删除Docker镜像..."
        docker rmi event-fusion-service:latest video-service:latest event-receiver:latest 2>/dev/null || true
    fi
    
    # 删除虚拟环境（如果存在）
    if [ -d "venv" ]; then
        print_info "删除Python虚拟环境..."
        rm -rf venv
    fi
    
    print_success "环境清理完成"
}

# 运行演示
run_demo() {
    print_info "运行演示脚本..."
    
    cd "$(dirname "$0")"
    python3 demo.py
}

# 运行负载测试
run_load_test() {
    print_info "运行负载测试..."
    
    cd "$(dirname "$0")"
    python3 load_test.py --requests 500 --workers 25
}

# 显示帮助信息
show_help() {
    echo "事件融合服务环境设置脚本"
    echo ""
    echo "用法: $0 [命令] [选项]"
    echo ""
    echo "命令:"
    echo "  setup           完整环境设置（检查依赖、构建镜像、启动服务）"
    echo "  check           检查必要工具和依赖"
    echo "  build           构建Docker镜像"
    echo "  start           启动服务"
    echo "  stop            停止服务"
    echo "  restart         重启服务"
    echo "  status          检查服务状态"
    echo "  demo            运行演示脚本"
    echo "  test            运行负载测试"
    echo "  clean           清理环境"
    echo "  help            显示此帮助信息"
    echo ""
    echo "选项:"
    echo "  --venv          创建Python虚拟环境"
    echo "  --images        清理时同时删除Docker镜像"
    echo ""
    echo "示例:"
    echo "  $0 setup --venv          # 完整设置并创建虚拟环境"
    echo "  $0 clean --images        # 清理环境并删除镜像"
    echo "  $0 demo                  # 运行演示脚本"
}

# 主函数
main() {
    case "${1:-help}" in
        setup)
            check_prerequisites
            install_python_deps $2
            build_images
            start_services
            print_success "环境设置完成！"
            print_info "你现在可以运行: $0 demo"
            ;;
        check)
            check_prerequisites
            ;;
        build)
            build_images
            ;;
        start)
            start_services
            ;;
        stop)
            stop_services
            ;;
        restart)
            stop_services
            start_services
            ;;
        status)
            check_services_health
            ;;
        demo)
            run_demo
            ;;
        test)
            run_load_test
            ;;
        clean)
            clean_environment $2
            ;;
        help|--help|-h)
            show_help
            ;;
        *)
            print_error "未知命令: $1"
            show_help
            exit 1
            ;;
    esac
}

# 运行主函数
main "$@"