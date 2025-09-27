import requests
import json
import time
import random
from datetime import datetime, timedelta
from typing import List, Dict, Any


class EventFusionDemo:
    """事件融合服务演示脚本"""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.session = requests.Session()
        
        # 事件类型映射
        self.event_types = {
            "01": "交通拥堵",
            "02": "车流量检测",
            "03": "车速检测", 
            "04": "抛洒物事件检测",
            "05": "逆行事件检测",
            "06": "机动车违法事件",
            "07": "异常停车事件",
            "08": "行人行走驻留事件",
            "09": "行人闯入事件检测",
            "10": "非机动车闯入事件检测",
            "11": "施工占道事件检测",
            "12": "起火/烟雾事件检测",
            "13": "车道路面检测",
            "14": "基础及周边设施检测",
            "15": "交通事故"
        }
        
        self.stakes = ["K0+900", "K0+800", "K1+000", "K1+100", "K1+200"]
        self.demo_events = []
    
    def create_demo_event(self, event_type: str = "01", stake_num: str = None, 
                         event_level: str = "3", direction: int = 1) -> Dict[str, Any]:
        """创建演示事件"""
        if stake_num is None:
            stake_num = random.choice(self.stakes)
        
        current_time = datetime.now()
        event_time = current_time.strftime("%Y-%m-%d %H:%M:%S")
        
        event = {
            "alarmID": f"DEMO{int(time.time() * 1000)}",
            "stakeNum": stake_num,
            "reportCount": 1,
            "eventTime": event_time,
            "eventType": event_type,
            "direction": direction,
            "eventLevel": event_level if event_type == "01" else None,
            "photoUrl": f"http://example.com/photo_{int(time.time())}.jpg",
            "videoUrl": None,
            "remark1": None,
            "remark2": None,
            "remark3": None
        }
        
        return event
    
    def send_event(self, event: Dict[str, Any]) -> Dict[str, Any]:
        """发送事件到融合服务"""
        try:
            response = self.session.post(
                f"{self.base_url}/api/v1/event",
                json=event,
                timeout=10
            )
            
            if response.status_code == 200:
                result = response.json()
                print(f"✅ 事件 {event['alarmID']} 发送成功")
                print(f"   类型: {self.event_types.get(event['eventType'], event['eventType'])}")
                print(f"   桩号: {event['stakeNum']}")
                print(f"   动作: {result.get('action', 'unknown')}")
                print(f"   消息: {result.get('message', '')}")
                return result
            else:
                print(f"❌ 事件发送失败: {response.status_code}")
                return {"success": False, "error": response.text}
                
        except Exception as e:
            print(f"❌ 事件发送异常: {str(e)}")
            return {"success": False, "error": str(e)}
    
    def get_fusion_status(self) -> Dict[str, Any]:
        """获取融合状态"""
        try:
            response = self.session.get(f"{self.base_url}/api/v1/status", timeout=10)
            
            if response.status_code == 200:
                return response.json()
            else:
                print(f"❌ 获取状态失败: {response.status_code}")
                return {"success": False, "error": response.text}
                
        except Exception as e:
            print(f"❌ 获取状态异常: {str(e)}")
            return {"success": False, "error": str(e)}
    
    def demo_basic_fusion(self):
        """演示基本事件融合功能"""
        print("\n" + "="*50)
        print("🎯 演示1: 基本事件融合功能")
        print("="*50)
        
        # 发送第一个拥堵事件
        event1 = self.create_demo_event("01", "K1+000", "3", 1)
        print("\n📤 发送第一个拥堵事件...")
        result1 = self.send_event(event1)
        
        time.sleep(2)
        
        # 发送相同类型的事件（应该被融合）
        event2 = self.create_demo_event("01", "K1+100", "4", 1)  # 相邻桩号
        print("\n📤 发送相邻桩号的相同类型事件（应该融合）...")
        result2 = self.send_event(event2)
        
        time.sleep(65)  # 等待静默窗口结束
        
        # 发送累计更新事件
        event3 = self.create_demo_event("01", "K1+000", "5", 1)
        print("\n📤 发送累计更新事件（静默窗口后）...")
        result3 = self.send_event(event3)
        
        self.demo_events.extend([event1, event2, event3])
    
    def demo_suppression_rules(self):
        """演示事件抑制规则"""
        print("\n" + "="*50)
        print("🎯 演示2: 事件抑制规则")
        print("="*50)
        
        # 发送严重拥堵事件
        severe_jam = self.create_demo_event("01", "K0+800", "5", 1)
        print("\n📤 发送严重拥堵事件...")
        self.send_event(severe_jam)
        
        time.sleep(2)
        
        # 发送应该被抑制的事件
        suppressed_events = [
            ("07", "异常停车事件"),
            ("08", "行人行走驻留事件"), 
            ("09", "行人闯入事件")
        ]
        
        for event_type, event_name in suppressed_events:
            event = self.create_demo_event(event_type, "K0+800", None, 1)
            print(f"\n📤 发送{event_name}（应该被抑制）...")
            self.send_event(event)
            time.sleep(1)
        
        time.sleep(2)
        
        # 发送施工占道事件
        construction = self.create_demo_event("11", "K1+200", None, 1)
        print("\n📤 发送施工占道事件...")
        self.send_event(construction)
        
        time.sleep(2)
        
        # 发送其他事件（应该被施工抑制）
        other_event = self.create_demo_event("15", "K1+200", None, 1)
        print("\n📤 发送交通事故事件（应该被施工抑制）...")
        self.send_event(other_event)
        
        self.demo_events.extend([severe_jam, construction])
    
    def demo_high_concurrency(self):
        """演示高并发处理"""
        print("\n" + "="*50)
        print("🎯 演示3: 高并发事件处理")
        print("="*50)
        
        import threading
        import concurrent.futures
        
        def send_concurrent_event(i):
            event = self.create_demo_event(
                random.choice(["01", "04", "07", "15"]),
                random.choice(self.stakes),
                random.choice(["2", "3", "4"]),
                random.choice([0, 1])
            )
            event["alarmID"] = f"CONCURRENT_{i}_{int(time.time() * 1000)}"
            return self.send_event(event)
        
        print("\n📤 发送50个并发事件...")
        
        start_time = time.time()
        with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
            futures = [executor.submit(send_concurrent_event, i) for i in range(50)]
            results = [future.result() for future in concurrent.futures.as_completed(futures)]
        
        end_time = time.time()
        
        successful = sum(1 for result in results if result.get("success", False))
        print(f"\n📊 并发测试结果:")
        print(f"   总事件数: 50")
        print(f"   成功处理: {successful}")
        print(f"   处理时间: {end_time - start_time:.2f}秒")
        print(f"   平均响应时间: {(end_time - start_time) / 50 * 1000:.2f}ms")
    
    def demo_new_event_threshold(self):
        """演示新事件阈值功能"""
        print("\n" + "="*50)
        print("🎯 演示4: 新事件阈值功能")
        print("="*50)
        
        # 发送初始事件
        event1 = self.create_demo_event("04", "K0+900", None, 1)
        print("\n📤 发送初始抛洒物事件...")
        self.send_event(event1)
        
        print("\n⏰ 等待2分钟以超过新事件阈值...")
        time.sleep(125)  # 等待超过新事件阈值（120秒）
        
        # 发送新事件（应该作为新事件处理）
        event2 = self.create_demo_event("04", "K0+900", None, 1)
        print("\n📤 发送相同位置的抛洒物事件（应该作为新事件）...")
        self.send_event(event2)
        
        self.demo_events.extend([event1, event2])
    
    def show_status_summary(self):
        """显示状态摘要"""
        print("\n" + "="*50)
        print("📊 当前系统状态")
        print("="*50)
        
        status = self.get_fusion_status()
        if status.get("success", False):
            data = status.get("data", {})
            
            print(f"\n📈 事件统计:")
            print(f"   缓存事件总数: {data.get('total_cached_events', 0)}")
            
            events_by_type = data.get('events_by_type', {})
            if events_by_type:
                print(f"\n📋 按类型统计:")
                for event_type, count in events_by_type.items():
                    type_name = self.event_types.get(event_type, event_type)
                    print(f"   {type_name} ({event_type}): {count}")
            
            events_by_stake = data.get('events_by_stake', {})
            if events_by_stake:
                print(f"\n📍 按桩号统计:")
                for stake, count in events_by_stake.items():
                    print(f"   {stake}: {count}")
            
            suppression_status = data.get('suppression_status', {})
            active_suppressions = 0
            for stake, status_dict in suppression_status.items():
                if any(status_dict.values()):
                    active_suppressions += sum(1 for v in status_dict.values() if v)
            
            print(f"\n🚫 抑制状态:")
            print(f"   活跃抑制规则数: {active_suppressions}")
        else:
            print("❌ 无法获取系统状态")
    
    def run_complete_demo(self):
        """运行完整演示"""
        print("🚀 启动事件融合服务演示")
        print("=" * 60)
        
        # 检查服务连接
        try:
            response = self.session.get(f"{self.base_url}/health", timeout=5)
            if response.status_code != 200:
                print("❌ 无法连接到事件融合服务")
                return
        except Exception as e:
            print(f"❌ 服务连接失败: {str(e)}")
            return
        
        print("✅ 事件融合服务连接正常")
        
        # 运行各项演示
        try:
            self.demo_basic_fusion()
            self.demo_suppression_rules()
            self.demo_high_concurrency()
            # self.demo_new_event_threshold()  # 注释掉长时间等待的演示
            
            self.show_status_summary()
            
            print("\n" + "="*60)
            print("🎉 演示完成！")
            print("="*60)
            
        except KeyboardInterrupt:
            print("\n\n⚠️ 演示被用户中断")
        except Exception as e:
            print(f"\n\n❌ 演示过程中发生错误: {str(e)}")


if __name__ == "__main__":
    # 可以通过命令行参数指定服务地址
    import sys
    
    base_url = "http://localhost:8000"
    if len(sys.argv) > 1:
        base_url = sys.argv[1]
    
    demo = EventFusionDemo(base_url)
    demo.run_complete_demo()