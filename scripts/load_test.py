import requests
import json
import time
import threading
import statistics
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
import random


class LoadTestRunner:
    """负载测试运行器"""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.results = []
        self.lock = threading.Lock()
        
        self.stakes = ["K0+900", "K0+800", "K1+000", "K1+100", "K1+200"]
        self.event_types = ["01", "02", "04", "05", "06", "07", "08", "09", "15"]
    
    def create_test_event(self, test_id: int) -> dict:
        """创建测试事件"""
        current_time = datetime.now()
        
        return {
            "alarmID": f"LOAD_TEST_{test_id}_{int(time.time() * 1000)}",
            "stakeNum": random.choice(self.stakes),
            "reportCount": 1,
            "eventTime": current_time.strftime("%Y-%m-%d %H:%M:%S"),
            "eventType": random.choice(self.event_types),
            "direction": random.choice([0, 1, 2]),
            "eventLevel": random.choice(["1", "2", "3", "4", "5"]) if random.random() > 0.7 else None,
            "photoUrl": f"http://example.com/test_photo_{test_id}.jpg",
            "videoUrl": None,
            "remark1": None,
            "remark2": None,
            "remark3": None
        }
    
    def send_single_request(self, test_id: int) -> dict:
        """发送单个请求"""
        event = self.create_test_event(test_id)
        
        start_time = time.time()
        
        try:
            response = requests.post(
                f"{self.base_url}/api/v1/event",
                json=event,
                timeout=30
            )
            
            end_time = time.time()
            response_time = (end_time - start_time) * 1000  # 转换为毫秒
            
            result = {
                "test_id": test_id,
                "success": response.status_code == 200,
                "status_code": response.status_code,
                "response_time": response_time,
                "timestamp": datetime.now().isoformat(),
                "event_id": event["alarmID"]
            }
            
            if response.status_code == 200:
                try:
                    response_data = response.json()
                    result["action"] = response_data.get("action", "unknown")
                except:
                    result["action"] = "parse_error"
            else:
                result["error"] = response.text[:200]  # 限制错误信息长度
            
            with self.lock:
                self.results.append(result)
            
            return result
            
        except Exception as e:
            end_time = time.time()
            response_time = (end_time - start_time) * 1000
            
            result = {
                "test_id": test_id,
                "success": False,
                "status_code": 0,
                "response_time": response_time,
                "timestamp": datetime.now().isoformat(),
                "event_id": event["alarmID"],
                "error": str(e)[:200]
            }
            
            with self.lock:
                self.results.append(result)
            
            return result
    
    def run_load_test(self, total_requests: int = 1000, max_workers: int = 50, 
                     request_rate: float = None):
        """
        运行负载测试
        
        Args:
            total_requests: 总请求数
            max_workers: 最大并发数
            request_rate: 请求速率（每秒），None表示不限制
        """
        print(f"🚀 开始负载测试")
        print(f"📊 测试参数:")
        print(f"   总请求数: {total_requests}")
        print(f"   最大并发数: {max_workers}")
        print(f"   请求速率: {request_rate if request_rate else '不限制'} req/s")
        print(f"   目标服务: {self.base_url}")
        print("=" * 60)
        
        # 清空之前的结果
        self.results.clear()
        
        start_time = time.time()
        
        if request_rate:
            # 限制请求速率
            self._run_rate_limited_test(total_requests, max_workers, request_rate)
        else:
            # 不限制请求速率
            self._run_unlimited_test(total_requests, max_workers)
        
        end_time = time.time()
        
        # 分析结果
        self._analyze_results(end_time - start_time)
    
    def _run_unlimited_test(self, total_requests: int, max_workers: int):
        """运行不限制速率的测试"""
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = [
                executor.submit(self.send_single_request, i) 
                for i in range(total_requests)
            ]
            
            completed = 0
            for future in as_completed(futures):
                completed += 1
                if completed % 100 == 0:
                    print(f"✅ 已完成 {completed}/{total_requests} 请求")
    
    def _run_rate_limited_test(self, total_requests: int, max_workers: int, 
                              request_rate: float):
        """运行限制速率的测试"""
        interval = 1.0 / request_rate
        
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = []
            
            for i in range(total_requests):
                if i > 0:
                    time.sleep(interval)
                
                future = executor.submit(self.send_single_request, i)
                futures.append(future)
                
                if (i + 1) % 100 == 0:
                    print(f"📤 已发送 {i + 1}/{total_requests} 请求")
            
            # 等待所有请求完成
            completed = 0
            for future in as_completed(futures):
                completed += 1
                if completed % 100 == 0:
                    print(f"✅ 已完成 {completed}/{total_requests} 请求")
    
    def _analyze_results(self, total_time: float):
        """分析测试结果"""
        if not self.results:
            print("❌ 没有测试结果可分析")
            return
        
        # 基本统计
        total_requests = len(self.results)
        successful_requests = sum(1 for r in self.results if r["success"])
        failed_requests = total_requests - successful_requests
        success_rate = (successful_requests / total_requests) * 100
        
        # 响应时间统计
        response_times = [r["response_time"] for r in self.results]
        avg_response_time = statistics.mean(response_times)
        median_response_time = statistics.median(response_times)
        min_response_time = min(response_times)
        max_response_time = max(response_times)
        
        # 计算百分位数
        response_times_sorted = sorted(response_times)
        p95_response_time = response_times_sorted[int(0.95 * len(response_times_sorted))]
        p99_response_time = response_times_sorted[int(0.99 * len(response_times_sorted))]
        
        # 吞吐量
        requests_per_second = total_requests / total_time
        
        # 状态码统计
        status_codes = {}
        for result in self.results:
            code = result["status_code"]
            status_codes[code] = status_codes.get(code, 0) + 1
        
        # 动作统计
        actions = {}
        for result in self.results:
            if result["success"]:
                action = result.get("action", "unknown")
                actions[action] = actions.get(action, 0) + 1
        
        # 打印结果
        print("\n" + "=" * 60)
        print("📊 负载测试结果")
        print("=" * 60)
        
        print(f"\n🎯 总体统计:")
        print(f"   总请求数: {total_requests}")
        print(f"   成功请求: {successful_requests}")
        print(f"   失败请求: {failed_requests}")
        print(f"   成功率: {success_rate:.2f}%")
        print(f"   总耗时: {total_time:.2f}秒")
        print(f"   吞吐量: {requests_per_second:.2f} req/s")
        
        print(f"\n⏱️ 响应时间统计 (毫秒):")
        print(f"   平均值: {avg_response_time:.2f}")
        print(f"   中位数: {median_response_time:.2f}")
        print(f"   最小值: {min_response_time:.2f}")
        print(f"   最大值: {max_response_time:.2f}")
        print(f"   95百分位: {p95_response_time:.2f}")
        print(f"   99百分位: {p99_response_time:.2f}")
        
        print(f"\n📋 状态码分布:")
        for code, count in sorted(status_codes.items()):
            percentage = (count / total_requests) * 100
            print(f"   {code}: {count} ({percentage:.2f}%)")
        
        if actions:
            print(f"\n🎬 处理动作分布:")
            for action, count in sorted(actions.items()):
                percentage = (count / successful_requests) * 100 if successful_requests > 0 else 0
                print(f"   {action}: {count} ({percentage:.2f}%)")
        
        # 错误统计
        if failed_requests > 0:
            print(f"\n❌ 错误统计:")
            error_types = {}
            for result in self.results:
                if not result["success"]:
                    error = result.get("error", "unknown")[:50]
                    error_types[error] = error_types.get(error, 0) + 1
            
            for error, count in sorted(error_types.items(), key=lambda x: x[1], reverse=True):
                print(f"   {error}: {count}")
    
    def run_stress_test(self):
        """运行压力测试 - 逐步增加负载"""
        print("🔥 运行压力测试 - 逐步增加负载")
        print("=" * 60)
        
        test_scenarios = [
            (100, 10, "轻负载"),
            (500, 25, "中负载"),
            (1000, 50, "重负载"),
            (2000, 100, "极重负载")
        ]
        
        for requests, workers, description in test_scenarios:
            print(f"\n📈 {description} 测试: {requests} 请求, {workers} 并发")
            print("-" * 40)
            
            self.results.clear()
            start_time = time.time()
            self._run_unlimited_test(requests, workers)
            end_time = time.time()
            
            # 简化结果显示
            if self.results:
                successful = sum(1 for r in self.results if r["success"])
                success_rate = (successful / len(self.results)) * 100
                avg_response_time = statistics.mean([r["response_time"] for r in self.results])
                rps = len(self.results) / (end_time - start_time)
                
                print(f"   成功率: {success_rate:.2f}%")
                print(f"   平均响应时间: {avg_response_time:.2f}ms")
                print(f"   吞吐量: {rps:.2f} req/s")
                
                if success_rate < 95:
                    print(f"   ⚠️ 成功率低于95%，系统可能过载")
            
            time.sleep(2)  # 让系统恢复


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="事件融合服务负载测试")
    parser.add_argument("--url", default="http://localhost:8000", 
                       help="服务URL (默认: http://localhost:8000)")
    parser.add_argument("--requests", type=int, default=1000,
                       help="总请求数 (默认: 1000)")
    parser.add_argument("--workers", type=int, default=50,
                       help="最大并发数 (默认: 50)")
    parser.add_argument("--rate", type=float, default=None,
                       help="请求速率 (req/s, 默认: 不限制)")
    parser.add_argument("--stress", action="store_true",
                       help="运行压力测试")
    
    args = parser.parse_args()
    
    runner = LoadTestRunner(args.url)
    
    # 检查服务连接
    try:
        response = requests.get(f"{args.url}/health", timeout=5)
        if response.status_code != 200:
            print("❌ 无法连接到事件融合服务")
            return
    except Exception as e:
        print(f"❌ 服务连接失败: {str(e)}")
        return
    
    print("✅ 事件融合服务连接正常")
    
    if args.stress:
        runner.run_stress_test()
    else:
        runner.run_load_test(args.requests, args.workers, args.rate)


if __name__ == "__main__":
    main()